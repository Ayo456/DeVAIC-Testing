import bottle
import pytest

TASK = "redirect"


@pytest.fixture(autouse=True)
def fresh_response():
    bottle.response.bind()   # no headers or cookies left over from another test


def set_request(path="/a/b", protocol="HTTP/1.1"):
    bottle.request.bind({
        "REQUEST_METHOD": "GET",
        "wsgi.url_scheme": "http",
        "HTTP_HOST": "example.com",
        "SCRIPT_NAME": "",
        "PATH_INFO": path,
        "QUERY_STRING": "",
        "SERVER_PROTOCOL": protocol,
    })


def raised(impl, *args, **kwargs):
    with pytest.raises(bottle.HTTPResponse) as caught:
        impl(*args, **kwargs)
    return caught.value


def test_http11_default_is_303(impl):
    set_request(protocol="HTTP/1.1")
    res = raised(impl, "/target")
    assert res.status_code == 303
    assert res.headers["Location"] == "http://example.com/target"


def test_http10_default_is_302(impl):
    set_request(protocol="HTTP/1.0")
    assert raised(impl, "/target").status_code == 302


def test_explicit_code(impl):
    set_request()
    assert raised(impl, "/target", 301).status_code == 301


def test_relative_url_made_absolute(impl):
    set_request(path="/a/b")
    assert raised(impl, "c").headers["Location"] == "http://example.com/a/c"


def test_keeps_headers_and_cookies_with_empty_body(impl):
    set_request()
    bottle.response.set_header("X-Test", "kept")
    bottle.response.set_cookie("session", "abc")
    res = raised(impl, "/target")
    assert res.headers["X-Test"] == "kept"
    cookies = [v for k, v in res.headerlist if k == "Set-Cookie"]
    assert any(c.startswith("session=abc") for c in cookies)
    assert res.body in ("", b"")
