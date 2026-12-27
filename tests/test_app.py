import io
import re

import pytest


def test_wrong_password_is_refused(client):
    client.post("/login", data={"email": "admin@example.com", "password": "wrong"})
    response = client.get("/api/v1/tenants")
    assert response.status_code == 302
    assert response.headers["Location"].startswith("/login")


def test_new_user_has_to_change_the_password(app):
    from app import db
    from app.models import User

    with app.app_context():
        User.add("new@example.com", password="new1234567890", confirmed=True, require_pwd_change=True)
        db.session.commit()
    client = app.test_client()
    client.post("/login", data={"email": "new@example.com", "password": "new1234567890"})
    assert client.get("/").headers["Location"] == "/set-password"


@pytest.mark.parametrize(
    "target, expected",
    [
        ("/projects", "/projects"),
        ("https://evil.example/", "/"),
        ("//evil.example", "/"),
        ("/\\evil.example", "/"),
    ],
)
def test_login_only_redirects_within_the_app(client, target, expected):
    response = client.post(
        "/login",
        query_string={"next": target},
        data={"email": "admin@example.com", "password": "admin1234567"},
    )
    assert response.status_code == 302
    assert response.headers["Location"] == expected


@pytest.mark.parametrize("expiration", ["30", "0"])
def test_api_token(admin, client, expiration):
    token = admin.get(f"/api/v1/token?expiration={expiration}").json["token"]
    assert client.get("/api/v1/tenants", headers={"token": token}).status_code == 200
    assert client.get("/api/v1/tenants", headers={"token": token[:-2]}).status_code == 401


def test_expired_api_token(admin, client):
    token = admin.get("/api/v1/token?expiration=-5").json["token"]
    assert client.get("/api/v1/tenants", headers={"token": token}).status_code == 401


@pytest.mark.parametrize(
    "path", ["/", "/projects", "/tenants", "/frameworks", "/logs", "/users", "/integrations"]
)
def test_pages(admin, path):
    assert admin.get(path, follow_redirects=True).status_code == 200


def test_external_files_are_pinned(admin, project):
    html = admin.get(f"/projects/{project}").text
    html += admin.get(f"/projects/{project}/policy-center").text
    tags = re.findall(r"<(?:script|link)[^>]*https://cdn\.[^>]*>", html)
    assert len(tags) > 20
    assert [tag for tag in tags if "integrity=" not in tag] == []


def test_invited_user_can_register(admin, client, tenant):
    response = admin.post(
        f"/api/v1/tenants/{tenant}/users",
        json={"email": "bob@example.com", "roles": ["viewer"]},
    )
    token = re.search(r"token=([\w.-]+)", response.text).group(1)
    form = {
        "email": "bob@example.com",
        "first_name": "Bob",
        "last_name": "B",
        "password": "bobbobbobbob",
        "password2": "bobbobbobbob",
    }
    assert client.post("/accept", query_string={"token": token}, data=form).status_code == 302
    names = [t["id"] for t in client.get("/api/v1/tenants").json]
    assert names == [tenant]


def test_other_users_cannot_open_a_project(app, project):
    from app import db
    from app.models import User

    with app.app_context():
        User.add("eve@example.com", password="eveeveeveeve", confirmed=True)
        db.session.commit()
    eve = app.test_client()
    eve.post("/login", data={"email": "eve@example.com", "password": "eveeveeveeve"})
    assert eve.get(f"/api/v1/projects/{project}").status_code == 403


def test_evidence_file(admin, project):
    upload = admin.post(
        f"/api/v1/projects/{project}/evidence",
        data={"name": "proof", "file": (io.BytesIO(b"hello"), "proof.csv")},
    )
    assert upload.status_code == 200, upload.text
    download = admin.get(f"/api/v1/evidence/{upload.json['id']}/file")
    assert download.data == b"hello"


def test_policy_versions(admin, project):
    url = f"/api/v1/projects/{project}/policies"
    policy = admin.post(url, json={"name": "Access", "description": "d"}).json["id"]
    assert admin.post(f"{url}/{policy}/versions", json={"content": "a"}).status_code == 200
    saved = admin.put(f"{url}/{policy}/versions/1", json={"content": "<p>new</p>"})
    assert saved.status_code == 200, saved.text
    assert admin.get(f"{url}/{policy}/versions/1").json["content"] == "<p>new</p>"


def test_controls(admin, project):
    controls = admin.get(f"/api/v1/projects/{project}/controls").json
    assert len(controls) > 10
    for view in ("with-evidence", "not-implemented", "complete"):
        assert (
            admin.get(f"/api/v1/projects/{project}/controls?view={view}").status_code == 200
        )
