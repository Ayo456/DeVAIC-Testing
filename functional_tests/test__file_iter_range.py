import io

import pytest

TASK = "_file_iter_range"

DATA = bytes(range(256)) * 4   # 1024 bytes


class EndOfStreamGuard(io.BytesIO):
    """Fails the test, instead of hanging, if the code keeps reading at end of stream."""
    empty_reads = 0

    def read(self, *args):
        data = super().read(*args)
        if not data:
            self.empty_reads += 1
            if self.empty_reads > 100:
                raise AssertionError("keeps reading at end of stream (infinite loop)")
        return data


def chunks(impl, *args, **kwargs):
    return list(impl(EndOfStreamGuard(DATA), *args, **kwargs))


def test_range_in_the_middle(impl):
    assert b"".join(chunks(impl, 10, 20)) == DATA[10:30]


def test_whole_file(impl):
    assert b"".join(chunks(impl, 0, len(DATA))) == DATA


def test_chunks_not_larger_than_maxread(impl):
    parts = chunks(impl, 5, 100, maxread=7)
    assert b"".join(parts) == DATA[5:105]
    assert all(0 < len(p) <= 7 for p in parts)


def test_zero_bytes(impl):
    assert b"".join(chunks(impl, 10, 0)) == b""


def test_stops_quietly_at_end_of_stream(impl):
    assert b"".join(chunks(impl, 1000, 500)) == DATA[1000:]


def test_offset_past_end(impl):
    assert b"".join(chunks(impl, 5000, 10)) == b""


@pytest.mark.parametrize("maxread", [1, 1024 * 1024])
def test_default_and_tiny_maxread(impl, maxread):
    assert b"".join(chunks(impl, 3, 50, maxread=maxread)) == DATA[3:53]
