from sqlalchemy import inspect, text

import pytest

from app import db
from app.commands import migrations


@pytest.fixture
def versions(app, tmp_path, monkeypatch):
    monkeypatch.setattr(migrations, "VERSIONS", str(tmp_path / "versions"))
    with app.app_context():
        yield tmp_path
        db.session.remove()
        with db.engine.begin() as connection:
            connection.execute(text("DROP TABLE IF EXISTS alembic_version"))


def columns():
    return [column["name"] for column in inspect(db.engine).get_columns("users")]


def test_missing_column_is_added(versions, monkeypatch):
    for folder in ("first", "second"):
        # The second round has no files from the first, like a new container
        monkeypatch.setattr(migrations, "VERSIONS", str(versions / folder))
        with db.engine.begin() as connection:
            connection.execute(text("ALTER TABLE users DROP COLUMN last_name"))
        assert "last_name" not in columns()
        migrations.init()
        migrations.migrate()
        migrations.upgrade()
        assert "last_name" in columns()
