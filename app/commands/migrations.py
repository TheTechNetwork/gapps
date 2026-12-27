import os

from alembic import command
from alembic.config import Config
from alembic.runtime.migration import MigrationContext
from alembic.script import ScriptDirectory

from app import db
from config import basedir

ENVIRONMENT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "migration_env")
VERSIONS = os.path.join(basedir, "migrations", "versions")


def get_config():
    config = Config(attributes={"db": db})
    config.set_main_option("script_location", ENVIRONMENT.replace("%", "%%"))
    config.set_main_option("version_locations", VERSIONS.replace("%", "%%"))
    config.set_main_option("path_separator", "newline")
    return config


def init():
    """Create the folder for the migrations"""
    os.makedirs(VERSIONS)


def migrate(message=None):
    """Write a migration for the differences between the models and the database"""
    config = get_config()
    known = {script.revision for script in ScriptDirectory.from_config(config).walk_revisions()}
    with db.engine.connect() as connection:
        applied = MigrationContext.configure(connection).get_current_heads()
    if not known.issuperset(applied):
        # The files are gone, for example because the container was recreated.
        # The new migration comes from the real tables, so start over.
        command.stamp(config, "base", purge=True)
    command.revision(config, message=message, autogenerate=True)


def stamp(revision="head"):
    """Mark the database as being at a revision, without running the migration"""
    command.stamp(get_config(), revision)


def upgrade(revision="head"):
    """Run the migrations up to a revision"""
    command.upgrade(get_config(), revision)
