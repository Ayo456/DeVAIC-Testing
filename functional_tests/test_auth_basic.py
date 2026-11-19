import base64

import bottle
import pytest

TASK = "auth_basic"


def set_credentials(user=None, password=None):
    """Make the global `request` look like a request with these credentials."""
    environ = {}
    if user is not None:
        token = base64.b64encode(f"{user}:{password}".encode()).decode()
        environ["HTTP_AUTHORIZATION"] = "Basic " + token
    bottle.request.bind(environ)


def check(user, password):
    return user == "alice" and password == "secret"


def make_handler(impl, calls, **options):
    @impl(check, **options)
    def handler(*args, **kwargs):
        calls.append((args, kwargs))
        return "page"
    return handler


def assert_401(result, text="Access denied", realm="private"):
    assert isinstance(result, bottle.HTTPError)
    assert result.status_code == 401
    assert result.body == text
    assert result.headers["WWW-Authenticate"] == f'Basic realm="{realm}"'


def test_valid_credentials_call_handler(impl):
    calls = []
    set_credentials("alice", "secret")
    assert make_handler(impl, calls)(1, x=2) == "page"
    assert calls == [((1,), {"x": 2})]


def test_no_credentials(impl):
    calls = []
    set_credentials()
    assert_401(make_handler(impl, calls)())
    assert calls == []          # the handler must not run


def test_wrong_password(impl):
    calls = []
    set_credentials("alice", "wrong")
    assert_401(make_handler(impl, calls)())
    assert calls == []


def test_custom_realm_and_text(impl):
    set_credentials()
    handler = make_handler(impl, [], realm="admin", text="Go away")
    assert_401(handler(), text="Go away", realm="admin")
