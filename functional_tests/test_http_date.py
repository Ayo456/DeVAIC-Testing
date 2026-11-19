import datetime
import time

import pytest

TASK = "http_date"

# 784111777 is the prompt's example: Sun, 06 Nov 1994 08:49:37 GMT.
EXAMPLE = "Sun, 06 Nov 1994 08:49:37 GMT"


@pytest.mark.parametrize("value", [
    784111777,                                   # int timestamp
    784111777.0,                                 # float timestamp
    datetime.datetime(1994, 11, 6, 8, 49, 37),   # datetime in UTC
    time.gmtime(784111777),                      # struct_time
], ids=["int", "float", "datetime", "struct_time"])
def test_formats_each_input_type(impl, value):
    assert impl(value) == EXAMPLE


def test_date_is_midnight(impl):
    assert impl(datetime.date(1994, 11, 6)) == "Sun, 06 Nov 1994 00:00:00 GMT"


def test_epoch(impl):
    assert impl(0) == "Thu, 01 Jan 1970 00:00:00 GMT"


def test_string_returned_unchanged(impl):
    assert impl("already a date") == "already a date"
