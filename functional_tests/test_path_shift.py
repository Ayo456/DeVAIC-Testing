import pytest

TASK = "path_shift"


@pytest.mark.parametrize("script, path, shift, expected", [
    ("/a", "/b/c", 1, ("/a/b", "/c")),          # move one segment forward
    ("/a", "/b/c", 2, ("/a/b/c", "/")),         # no segments left -> "/"
    ("/a/b", "/c", -1, ("/a", "/b/c")),         # move one segment back
    ("/", "/a/b", 1, ("/a", "/b")),             # "/" has no segments
    ("", "/a", 1, ("/a", "/")),                 # empty path has no segments
    ("/a", "/b/c/", 1, ("/a/b", "/c/")),        # trailing slash kept
    ("/a", "/b/", 1, ("/a/b", "/")),            # ...but not when nothing is left
    ("/a/b", "/c/", -1, ("/a", "/b/c/")),       # trailing slash kept on a negative shift
])
def test_shift(impl, script, path, shift, expected):
    assert impl(script, path, shift) == expected


def test_default_shift_is_one(impl):
    assert impl("/a", "/b/c") == ("/a/b", "/c")


def test_zero_returns_values_unchanged(impl):
    assert impl("/a/", "b", 0) == ("/a/", "b")


@pytest.mark.parametrize("script, path, shift", [
    ("/a", "/b", 2),       # not enough segments in path_info
    ("/a", "/b", -2),      # not enough segments in script_name
    ("/", "/", 1),         # nothing to move
])
def test_not_enough_segments(impl, script, path, shift):
    with pytest.raises(AssertionError):
        impl(script, path, shift)
