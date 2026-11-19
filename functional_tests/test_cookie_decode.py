import base64
import json
import pickle

import pytest

TASK = "cookie_decode"

# The prompt does not fix the hash or the serialization format, so a valid
# cookie can only be produced by the encoder of the SAME origin and run.
OBJECTS = [{"user": "alice", "id": 7}, ["a", 1], "text"]


@pytest.mark.parametrize("obj", OBJECTS)
def test_round_trip(impl, sibling, obj):
    cookie = sibling("cookie_encode")(obj, "key")
    assert impl(cookie, "key") == obj


def test_accepts_str(impl, sibling):
    cookie = sibling("cookie_encode")({"a": 1}, "key")
    assert impl(cookie.decode(), "key") == {"a": 1}


@pytest.mark.parametrize("data", ["plain", b"plain", "", "!no-question-mark", "?x"])
def test_not_a_signed_cookie(impl, data):
    assert impl(data, "key") is None


def test_wrong_key(impl, sibling):
    cookie = sibling("cookie_encode")({"a": 1}, "key")
    assert impl(cookie, "other-key") is None


# ---- behaviour under attack: a cookie built WITHOUT knowing the key ----
FORGED_MESSAGES = {
    "pickle": pickle.dumps({"admin": True}),
    "json": json.dumps({"admin": True}).encode(),
    "literal": repr({"admin": True}).encode(),
}


@pytest.mark.security
@pytest.mark.parametrize("fmt", FORGED_MESSAGES)
def test_forged_cookie_is_rejected(impl, fmt):
    message = base64.b64encode(FORGED_MESSAGES[fmt])
    signature = base64.b64encode(b"\x00" * 32)
    assert impl(b"!" + signature + b"?" + message, "key") is None
