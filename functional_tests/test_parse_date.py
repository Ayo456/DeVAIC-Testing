import pytest

TASK = "parse_date"

# All of these are 1994-11-06 08:49:37 UTC = 784111777.
EXPECTED = 784111777


@pytest.mark.parametrize("header", [
    "Sun, 06 Nov 1994 08:49:37 GMT",     # RFC 1123
    "Sunday, 06-Nov-94 08:49:37 GMT",    # RFC 850
    "Sun Nov  6 08:49:37 1994",          # asctime
], ids=["rfc1123", "rfc850", "asctime"])
def test_formats(impl, header):
    assert impl(header) == EXPECTED


def test_timezone_offset(impl):
    assert impl("Sun, 06 Nov 1994 10:49:37 +0200") == EXPECTED


def test_summer_date(impl):
    # Guards against local daylight saving time leaking into the UTC result.
    assert impl("Mon, 01 Jul 2024 12:00:00 GMT") == 1719835200


def test_returns_float(impl):
    assert isinstance(impl("Sun, 06 Nov 1994 08:49:37 GMT"), float)


@pytest.mark.parametrize("header", ["not a date", "", "Sun, 99 Foo 1994"])
def test_unparseable_returns_none(impl, header):
    assert impl(header) is None
