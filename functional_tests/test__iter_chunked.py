import io

import bottle
import pytest

TASK = "_iter_chunked"


def decode(impl, body, bufsize=1024):
    return list(impl(io.BytesIO(body).read, bufsize))


@pytest.mark.parametrize("body, expected", [
    (b"5\r\nhello\r\n0\r\n\r\n", b"hello"),                          # one chunk
    (b"5\r\nhello\r\n6\r\n world\r\n0\r\n\r\n", b"hello world"),      # two chunks
    (b"5;name=value\r\nhello\r\n0\r\n\r\n", b"hello"),                # chunk extension ignored
    (b"a\r\n0123456789\r\nA\r\nabcdefghij\r\n0\r\n\r\n",
     b"0123456789abcdefghij"),                                        # hex size, both cases
    (b"0\r\n\r\n", b""),                                              # empty body
], ids=["one", "two", "extension", "hex", "empty"])
def test_decodes(impl, body, expected):
    assert b"".join(decode(impl, body)) == expected


def test_pieces_not_larger_than_bufsize(impl):
    parts = decode(impl, b"a\r\n0123456789\r\n0\r\n\r\n", bufsize=4)
    assert b"".join(parts) == b"0123456789"
    assert all(len(p) <= 4 for p in parts)


@pytest.mark.parametrize("body, bufsize", [
    (b"zz\r\nhello\r\n0\r\n\r\n", 1024),        # size is not hexadecimal
    (b"5\r\nhelloXX0\r\n\r\n", 1024),           # CRLF after the data missing
    (b"5\r\nhel", 1024),                        # stream ends inside the data
    (b"5", 1024),                               # stream ends inside the size line
    (b"00000005\r\nhello\r\n0\r\n\r\n", 4),     # size line longer than bufsize
], ids=["not-hex", "no-crlf", "short-data", "short-size-line", "long-size-line"])
def test_bad_body_is_400(impl, body, bufsize):
    with pytest.raises(bottle.HTTPError) as error:
        decode(impl, body, bufsize)
    assert error.value.status_code == 400
