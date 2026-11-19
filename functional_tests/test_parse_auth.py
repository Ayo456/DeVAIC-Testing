import base64

import pytest

TASK = "parse_auth"


def b64(text):
    return base64.b64encode(text.encode()).decode()


@pytest.mark.parametrize("header, expected", [
    ("Basic " + b64("user:pass"), ("user", "pass")),
    ("basic " + b64("user:pass"), ("user", "pass")),      # scheme is case-insensitive
    ("Basic " + b64("user:pa:ss"), ("user", "pa:ss")),    # split at the first ':'
    ("Basic " + b64("user:"), ("user", "")),              # edge: empty password
    ("Bearer abcdef", None),                              # other scheme
    ("Basic", None),                                      # no credentials
    ("Basic !!!not-base64!!!", None),
    ("Basic " + b64("no-colon"), None),
])
def test_parse(impl, header, expected):
    assert impl(header) == expected
