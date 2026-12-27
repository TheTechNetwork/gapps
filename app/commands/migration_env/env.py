"""Run by Alembic for every "manage.py db" command"""

from alembic import context

db = context.config.attributes["db"]


def include_object(item, name, type_, reflected, compare_to):
    """
    The models mark their primary keys as unique as well. Postgres does not keep a
    second constraint for that, so it would show up as a difference every time.
    """
    return type_ != "unique_constraint" or set(item.columns.keys()) != set(
        item.table.primary_key.columns.keys()
    )


with db.engine.connect() as connection:
    context.configure(
        connection=connection,
        target_metadata=db.metadata,
        include_object=include_object,
    )
    with context.begin_transaction():
        context.run_migrations()
