"""
The database layer: plain SQLAlchemy with one session per app context.

`db` offers the column types, relationships and session that the models use, and
every model gets a `query` attribute, e.g. User.query.filter(...).first()
"""

import sqlalchemy as sa
from flask import abort, current_app
from flask.globals import app_ctx
from sqlalchemy import orm


class Query(orm.Query):
    def get(self, id):
        model = self.column_descriptions[0]["entity"]
        return self.session.get(model, id) if id is not None else None

    def first_or_404(self):
        if (record := self.first()) is None:
            abort(404)
        return record


class Session(orm.Session):
    def get_bind(self, mapper=None, **kwargs):
        return current_app.extensions["db_engine"]


class _QueryProperty:
    def __init__(self, db):
        self.db = db

    def __get__(self, instance, model):
        return self.db.session.query(model)


class Database:
    Boolean = sa.Boolean
    Column = sa.Column
    DateTime = sa.DateTime
    ForeignKey = sa.ForeignKey
    Integer = sa.Integer
    JSON = sa.JSON
    String = sa.String
    Unicode = sa.Unicode
    UniqueConstraint = sa.UniqueConstraint

    def __init__(self):
        class Model(orm.DeclarativeBase):
            query = _QueryProperty(self)

        self.Model = Model
        self.session = orm.scoped_session(
            orm.sessionmaker(class_=Session, query_cls=Query),
            scopefunc=self._session_scope,
        )

    @staticmethod
    def _session_scope():
        return id(app_ctx._get_current_object())

    def init_app(self, app):
        app.extensions["db_engine"] = sa.create_engine(
            app.config["SQLALCHEMY_DATABASE_URI"], pool_pre_ping=True
        )
        app.teardown_appcontext(self._close_session)

    def _close_session(self, error):
        if not self.session.registry.has():
            return
        try:
            # Changes that a view left uncommitted are kept unless it failed
            if error is None:
                self.session.commit()
        finally:
            self.session.remove()

    @property
    def engine(self):
        return current_app.extensions["db_engine"]

    @property
    def metadata(self):
        return self.Model.metadata

    def create_all(self):
        self.metadata.create_all(self.engine)

    def drop_all(self):
        self.metadata.drop_all(self.engine)

    @staticmethod
    def backref(name, **kwargs):
        return orm.backref(name, **{"query_class": Query, **kwargs})

    @classmethod
    def relationship(cls, *args, **kwargs):
        if isinstance(kwargs.get("backref"), str):
            kwargs["backref"] = cls.backref(kwargs["backref"])
        return orm.relationship(*args, **{"query_class": Query, **kwargs})
