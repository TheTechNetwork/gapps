import os

import pytest

URI = os.environ.get("TEST_DATABASE_URI")
if not URI:
    pytest.exit("Set TEST_DATABASE_URI to an empty Postgres database", returncode=2)
# The configuration is read when the app is imported
os.environ["SQLALCHEMY_DATABASE_URI"] = URI
os.environ["SECRET_KEY"] = "only-for-the-tests"
os.environ["DEFAULT_EMAIL"] = "admin@example.com"
os.environ["DEFAULT_PASSWORD"] = "admin1234567"

from app import create_app, db  # noqa: E402
from app.commands import force_drop_all_tables, init_db  # noqa: E402
from app.models import User  # noqa: E402


@pytest.fixture(scope="session")
def app(tmp_path_factory):
    app = create_app("default")
    app.config["EVIDENCE_FOLDER"] = str(tmp_path_factory.mktemp("evidence"))
    with app.app_context():
        force_drop_all_tables()
        init_db()
        User.find_by_email("admin@example.com").set_password("admin1234567")
        db.session.commit()
    yield app
    with app.app_context():
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def admin(app):
    client = app.test_client()
    response = client.post(
        "/login", data={"email": "admin@example.com", "password": "admin1234567"}
    )
    assert response.status_code == 302
    return client


@pytest.fixture(scope="session")
def tenant(app):
    from app.models import Tenant, User

    with app.app_context():
        user = User.find_by_email("admin@example.com")
        tenant = Tenant.create(user, "Acme", "admin@example.com", init_data=True)
        return tenant.id


@pytest.fixture(scope="session")
def project(app, tenant):
    client = app.test_client()
    client.post("/login", data={"email": "admin@example.com", "password": "admin1234567"})
    response = client.post(
        f"/api/v1/tenants/{tenant}/projects",
        json={"name": "CMMC", "description": "d", "framework": "cmmc_v2", "level-1": True},
    )
    assert response.status_code == 200, response.text
    return next(
        p["id"]
        for p in client.get(f"/api/v1/tenants/{tenant}/projects").json
        if p["name"] == "CMMC"
    )
