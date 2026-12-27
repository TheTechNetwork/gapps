"""
Keeps the id of the signed in user in the session cookie and offers that user as
`current_user`, in views as well as in templates.
"""

from flask import g, has_request_context, session
from werkzeug.local import LocalProxy

SESSION_KEY = "_user_id"


class UserMixin:
    @property
    def is_authenticated(self):
        """A disabled account counts as signed out"""
        return self.is_active


class AnonymousUser:
    id = None
    is_active = False
    is_authenticated = False


class LoginManager:
    def __init__(self):
        self._load_user = None

    def init_app(self, app):
        app.context_processor(lambda: {"current_user": get_current_user()})

    def user_loader(self, function):
        self._load_user = function
        return function

    def load(self):
        user_id = session.get(SESSION_KEY)
        user = self._load_user(user_id) if user_id is not None else None
        return user or AnonymousUser()


login = LoginManager()


def get_current_user():
    if not has_request_context():
        return None
    if "_current_user" not in g:
        g._current_user = login.load()
    return g._current_user


def login_user(user):
    """Returns False, and does not sign in, if the account is disabled"""
    if not user.is_active:
        return False
    session[SESSION_KEY] = user.id
    g._current_user = user
    return True


def logout_user():
    session.pop(SESSION_KEY, None)
    g._current_user = AnonymousUser()


current_user = LocalProxy(get_current_user)
