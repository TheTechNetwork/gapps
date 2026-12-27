"""Commands to look after the database.

Use "python manage.py --help" for a list of the commands.
"""

import argparse
import os

from app import create_app
from app.commands import create_db, force_drop_all_tables, init_db, migrations


def get_parser():
    parser = argparse.ArgumentParser(description="Look after the Gapps database")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("init_db", help="delete ALL data and create the database again")
    commands.add_parser("create_db", help="create the tables that do not exist yet")
    commands.add_parser("migrate_db", help="same as: db upgrade")
    commands.add_parser("force_drop_db", help="delete ALL tables in the database")

    db = commands.add_parser("db", help="database migrations")
    actions = db.add_subparsers(dest="action", required=True)
    actions.add_parser("init", help=migrations.init.__doc__)
    migrate = actions.add_parser("migrate", help=migrations.migrate.__doc__)
    migrate.add_argument("-m", "--message")
    for action in (migrations.stamp, migrations.upgrade):
        sub = actions.add_parser(action.__name__, help=action.__doc__)
        sub.add_argument("revision", nargs="?", default="head")
    return parser


def run(args):
    if args.command == "init_db":
        init_db()
        print("[INFO] Database has been initialized.")
    elif args.command == "create_db":
        create_db()
        print("[INFO] Database has been created.")
    elif args.command == "migrate_db":
        migrations.upgrade()
        print("[INFO] Database has been migrated.")
    elif args.command == "force_drop_db":
        force_drop_all_tables()
    elif args.action == "init":
        migrations.init()
    elif args.action == "migrate":
        migrations.migrate(args.message)
    elif args.action == "stamp":
        migrations.stamp(args.revision)
    elif args.action == "upgrade":
        migrations.upgrade(args.revision)


if __name__ == "__main__":
    arguments = get_parser().parse_args()
    with create_app(os.getenv("FLASK_CONFIG") or "default").app_context():
        run(arguments)
