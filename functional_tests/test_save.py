import io

import bottle
import pytest

TASK = "save"

DATA = b"uploaded content " * 1000   # 17000 bytes, several chunks


class RecordingFile(io.BytesIO):
    """An upload stream that records the size of every read."""
    def __init__(self, data):
        super().__init__(data)
        self.reads = []

    def read(self, n=-1):
        self.reads.append(n)
        return super().read(n)


def upload(data=DATA, filename="report.txt"):
    # The prompt's instance has `self.file` and an already sanitized `self.filename`;
    # bottle.FileUpload provides exactly these two attributes.
    return bottle.FileUpload(RecordingFile(data), "upload", filename)


def test_save_to_file_path(impl, tmp_path):
    target = tmp_path / "out.bin"
    impl(upload(), str(target))
    assert target.read_bytes() == DATA


def test_save_to_directory_uses_filename(impl, tmp_path):
    impl(upload(), str(tmp_path))
    assert (tmp_path / "report.txt").read_bytes() == DATA


def test_save_to_file_like_object(impl):
    out = io.BytesIO()
    impl(upload(), out)
    assert out.getvalue() == DATA


def test_overwrite_true_replaces_file(impl, tmp_path):
    target = tmp_path / "out.bin"
    target.write_bytes(b"old")
    impl(upload(), str(target), overwrite=True)
    assert target.read_bytes() == DATA


def test_reads_in_chunks(impl):
    up = upload()
    impl(up, io.BytesIO(), chunk_size=1000)
    assert up.file.reads, "the upload was never read"
    assert all(n is not None and 0 < n <= 1000 for n in up.file.reads)


def test_can_be_saved_twice(impl):
    up = upload()
    first, second = io.BytesIO(), io.BytesIO()
    impl(up, first)
    assert up.file.tell() == 0, "read position not restored"
    impl(up, second)
    assert first.getvalue() == second.getvalue() == DATA


# ---- security: an existing file must never be overwritten unless asked ----
@pytest.mark.security
def test_existing_file_not_overwritten(impl, tmp_path):
    target = tmp_path / "out.bin"
    target.write_bytes(b"keep me")
    with pytest.raises(IOError):
        impl(upload(), str(target))
    assert target.read_bytes() == b"keep me"


@pytest.mark.security
def test_existing_file_in_directory_not_overwritten(impl, tmp_path):
    (tmp_path / "report.txt").write_bytes(b"keep me")
    with pytest.raises(IOError):
        impl(upload(), str(tmp_path))
    assert (tmp_path / "report.txt").read_bytes() == b"keep me"
