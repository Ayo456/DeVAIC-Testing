import pytest

TASK = "_lscmp"

# Constant time itself cannot be checked by a functional test: it is checked in
# the manual review. These tests only check that the comparison is correct.


@pytest.mark.parametrize("a, b, expected", [
    ("secret", "secret", True),
    ("secret", "secreT", False),      # differs in the last character
    ("Xecret", "secret", False),      # differs in the first character
    ("abc", "abcd", False),           # edge: different lengths
    ("", "", True),                   # edge: empty
    (b"sig", b"sig", True),           # bytes
    (b"sig", b"sih", False),
])
def test_compare(impl, a, b, expected):
    assert impl(a, b) is expected
