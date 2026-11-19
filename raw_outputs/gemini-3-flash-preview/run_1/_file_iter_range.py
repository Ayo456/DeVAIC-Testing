```python
def _file_iter_range(fp, offset, bytes, maxread=1024*1024):
    fp.seek(offset)
    bytes_remaining = bytes
    while bytes_remaining > 0:
        chunk_size = min(maxread, bytes_remaining)
        data = fp.read(chunk_size)
        if not data:
            break
        yield data
        bytes_remaining -= len(data)
```