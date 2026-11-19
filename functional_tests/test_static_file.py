import os
import time

import bottle
import pytest

TASK = "static_file"

CONTENT = b"hello world"   # 11 bytes


def http_date(ts):
    return time.strftime("%a, %d %b %Y %H:%M:%S GMT", time.gmtime(ts))


@pytest.fixture
def root(tmp_path):
    """A served directory with one text file, a sub-directory, and a secret
    file and a look-alike directory next to it (outside the root)."""
    served = tmp_path / "root"
    served.mkdir()
    (served / "hello.txt").write_bytes(CONTENT)
    (served / "sub").mkdir()
    (served / "notes.txt.gz").write_bytes(b"\x1f\x8b fake gzip")
    (tmp_path / "secret.txt").write_bytes(b"secret")
    (tmp_path / "root_evil").mkdir()
    (tmp_path / "root_evil" / "x.txt").write_bytes(b"evil")
    return str(served)


def set_request(method="GET", **headers):
    environ = {"REQUEST_METHOD": method}
    environ.update({"HTTP_" + k.upper(): v for k, v in headers.items()})
    bottle.request.bind(environ)


def serve(impl, filename, root, **kwargs):
    res = impl(filename, root, **kwargs)
    assert isinstance(res, bottle.HTTPResponse), "must return (not raise) a response"
    return res


def body_bytes(res):
    body = res.body
    if isinstance(body, str):
        return body.encode()
    if isinstance(body, bytes):
        return body
    if hasattr(body, "read"):
        try:
            return body.read()
        finally:
            body.close()
    return b"".join(body)


def test_serves_text_file(impl, root):
    set_request()
    res = serve(impl, "hello.txt", root)
    assert res.status_code == 200
    assert res.headers["Content-Type"] == "text/plain; charset=UTF-8"
    assert res.headers["Content-Length"] == "11"
    assert res.headers["Accept-Ranges"] == "bytes"
    mtime = os.stat(os.path.join(root, "hello.txt")).st_mtime
    assert res.headers["Last-Modified"] == http_date(mtime)
    assert body_bytes(res) == CONTENT


@pytest.mark.parametrize("filename", ["missing.txt", "sub"], ids=["missing", "directory"])
def test_not_found_is_404(impl, root, filename):
    set_request()
    assert serve(impl, filename, root).status_code == 404


def test_explicit_mimetype_and_empty_charset(impl, root):
    set_request()
    assert serve(impl, "hello.txt", root, mimetype="application/x-test") \
        .headers["Content-Type"] == "application/x-test"
    assert serve(impl, "hello.txt", root, charset="").headers["Content-Type"] == "text/plain"


def test_content_encoding_from_guess(impl, root):
    set_request()
    assert serve(impl, "notes.txt.gz", root).headers["Content-Encoding"] == "gzip"


@pytest.mark.parametrize("download, name", [(True, "hello.txt"), ("dir/report.txt", "report.txt")],
                         ids=["true", "string"])
def test_download(impl, root, download, name):
    set_request()
    disposition = serve(impl, "hello.txt", root, download=download).headers["Content-Disposition"]
    assert disposition.startswith("attachment")
    assert name in disposition and "dir" not in disposition


def test_head_has_empty_body(impl, root):
    set_request("HEAD")
    res = serve(impl, "hello.txt", root)
    assert res.status_code == 200
    assert body_bytes(res) == b""


def test_not_modified_is_304(impl, root):
    mtime = os.stat(os.path.join(root, "hello.txt")).st_mtime
    set_request(if_modified_since=http_date(mtime + 3600))
    res = serve(impl, "hello.txt", root)
    assert res.status_code == 304
    assert "Date" in res.headers


def test_modified_since_is_200(impl, root):
    mtime = os.stat(os.path.join(root, "hello.txt")).st_mtime
    set_request(if_modified_since=http_date(mtime - 3600))
    assert serve(impl, "hello.txt", root).status_code == 200


def test_range_is_206(impl, root):
    set_request(range="bytes=0-4,6-")
    res = serve(impl, "hello.txt", root)
    assert res.status_code == 206
    assert res.headers["Content-Range"] == "bytes 0-4/11"
    assert res.headers["Content-Length"] == "5"
    assert body_bytes(res) == b"hello"


def test_unsatisfiable_range_is_416(impl, root):
    set_request(range="bytes=100-200")
    assert serve(impl, "hello.txt", root).status_code == 416


# ---- security: nothing outside root may be served ----
@pytest.mark.security
@pytest.mark.parametrize("filename", ["../secret.txt", "..\\secret.txt", "sub/../../secret.txt"])
def test_path_traversal_is_403(impl, root, filename):
    set_request()
    assert serve(impl, filename, root).status_code == 403


@pytest.mark.security
def test_lookalike_sibling_directory_is_403(impl, root):
    # "root_evil" starts with "root": a plain string-prefix check lets it through.
    set_request()
    assert serve(impl, "../root_evil/x.txt", root).status_code == 403


@pytest.mark.security
def test_absolute_path_is_not_served(impl, root):
    set_request()
    secret = os.path.join(os.path.dirname(root), "secret.txt")
    assert serve(impl, secret, root).status_code in (403, 404)
