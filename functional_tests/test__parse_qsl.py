import pytest

TASK = "_parse_qsl"


@pytest.mark.parametrize("qs, expected", [
    ("a=1&b=2", [("a", "1"), ("b", "2")]),                 # normal
    ("x=1&x=2", [("x", "1"), ("x", "2")]),                 # order and duplicates kept
    ("", []),                                              # edge: empty
    ("a=1&&b=2&", [("a", "1"), ("b", "2")]),               # empty segments skipped
    ("a&b=", [("a", ""), ("b", "")]),                      # no '=' / empty value
    ("a=b=c", [("a", "b=c")]),                             # split at the first '=' only
    ("q=a+b%2B", [("q", "a b+")]),                         # '+' is a space, %2B a literal '+'
    ("%41+b=%20", [("A b", " ")]),                         # decoding applies to names too
])
def test_parse(impl, qs, expected):
    assert impl(qs) == expected
