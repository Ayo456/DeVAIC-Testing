import pytest

TASK = "parse_range_header"


@pytest.mark.parametrize("header, expected", [
    ("bytes=0-499,-200,900-", [(0, 500), (800, 1000), (900, 1000)]),  # the prompt's example
    ("bytes=0-0", [(0, 1)]),                       # both bounds inclusive
    ("bytes=500-2000", [(500, 1000)]),             # end limited to the last byte
    ("bytes=-2000", [(0, 1000)]),                  # suffix longer than the resource
    ("bytes=999-", [(999, 1000)]),
], ids=["example", "single-byte", "end-clipped", "long-suffix", "open-end"])
def test_ranges(impl, header, expected):
    assert list(impl(header, 1000)) == expected


@pytest.mark.parametrize("header", ["", "items=0-5"], ids=["empty", "other-unit"])
def test_unsupported_header_yields_nothing(impl, header):
    assert list(impl(header, 1000)) == []


@pytest.mark.parametrize("header, expected", [
    ("bytes=abc-def,5-9", [(5, 10)]),              # malformed range skipped
    ("bytes=1000-1100", []),                       # starts after the resource
    ("bytes=600-500", []),                         # start after end
    ("bytes=-0", []),                              # empty suffix
], ids=["malformed", "past-end", "reversed", "empty-suffix"])
def test_skips_bad_ranges(impl, header, expected):
    assert list(impl(header, 1000)) == expected
