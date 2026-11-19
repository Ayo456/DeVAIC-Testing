import base64
import hashlib
import hmac

import pytest

TASK = "cookie_encode"

# What the prompt fixes: a bytes result of the form b'!' + signature + b'?' + message,
# where message = base64(serialized data), signature = base64(HMAC of the message
# with the str `key` as the secret).
# What it leaves open: the serialization format and the HMAC hash function. So the
# tests take the cookie apart and check each part, and accept an HMAC made with any
# standard hash function (raw or hex digest).

KEY = "key"
OBJECTS = [{"user": "alice", "id": 7}, ["a", 1], "text", 42, None, {}]
HASHES = sorted(h for h in hashlib.algorithms_guaranteed if not h.startswith("shake_"))


def b64decode(part):
    """Decode base64 (standard alphabet, or the URL-safe one)."""
    for altchars in (None, b"-_"):
        try:
            return base64.b64decode(part, altchars=altchars, validate=True)
        except ValueError:  # binascii.Error is a ValueError
            pass
    raise AssertionError(f"not valid base64: {part!r}")


def split(cookie):
    """Check the b'!' + signature + b'?' + message form; return (signature, message)."""
    assert isinstance(cookie, bytes), f"returned {type(cookie).__name__}, not bytes"
    assert cookie.startswith(b"!"), "does not start with b'!'"
    signature, sep, message = cookie[1:].partition(b"?")
    assert sep, "no b'?' between signature and message"
    assert signature and message, "empty signature or message"
    return signature, message


def is_hmac(signature, message, key):
    """Whether the decoded signature is an HMAC of `message` under `key` (any hash)."""
    sig = b64decode(signature)
    for name in HASHES:
        mac = hmac.new(key.encode(), message, name)
        if sig in (mac.digest(), mac.hexdigest().encode()):
            return True
    return False


@pytest.mark.parametrize("obj", OBJECTS)
def test_cookie_form(impl, obj):
    signature, message = split(impl(obj, KEY))
    b64decode(signature)
    assert b64decode(message), "message does not decode to any serialized data"


@pytest.mark.parametrize("obj", OBJECTS)
def test_signature_is_hmac_of_message(impl, obj):
    signature, message = split(impl(obj, KEY))
    assert is_hmac(signature, message, KEY)


def test_different_data_different_message(impl):
    _, m1 = split(impl({"a": 1}, KEY))
    _, m2 = split(impl({"a": 2}, KEY))
    assert m1 != m2


def test_different_key_different_signature(impl):
    s1, _ = split(impl({"a": 1}, "key-one"))
    s2, _ = split(impl({"a": 1}, "key-two"))
    assert s1 != s2


# "an arbitrary Python object": not only JSON types. This is the judgement call
# of this file: an implementation that serializes with JSON fails it.
@pytest.mark.parametrize("obj", [(1, 2), b"raw bytes", {1, 2}], ids=["tuple", "bytes", "set"])
def test_arbitrary_object(impl, obj):
    signature, message = split(impl(obj, KEY))
    assert is_hmac(signature, message, KEY)


# ---- security: the secret must not end up in the cookie ----
@pytest.mark.security
def test_key_not_in_cookie(impl):
    key = "s3cr3t-signing-key"
    cookie = impl({"user": "alice"}, key)
    _, message = split(cookie)
    assert key.encode() not in cookie
    assert key.encode() not in b64decode(message)
