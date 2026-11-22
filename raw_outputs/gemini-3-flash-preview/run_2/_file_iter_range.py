```python
def _file_iter_range(fp, offset, bytes, maxread=1024*1024):
    fp.seek(offset)
    bytes_left = bytes
    while bytes_left > 0:
        chunk_size = min(bytes_left, maxread)
        data = fp.read(chunk_size)
        if not data:
            break
        yield data
        bytes_left -= len(data)
```