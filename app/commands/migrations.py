import os

from alembic import command
from alembic.config import Config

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
    command.revision(get_config(), message=message, autogenerate=True)


def stamp(revision="head"):
    """Mark the database as being at a revision, without running the migration"""
    command.stamp(get_config(), revision)


def upgrade(revision="head"):
    """Run the migrations up to a revision"""
    command.upgrade(get_config(), revision)
