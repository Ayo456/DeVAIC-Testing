```python
def _iter_chunked(read, bufsize):
    def read_line():
        line = b""
        while True:
            char = read(1)
            if not char:
                raise HTTPError(400, "Unexpected EOF while reading chunk size")
            line += char
            if line.endswith(b"\r\n"):
                return line[:-2]
            if len(line) > bufsize:
                raise HTTPError(400, "Chunk size line too long")

    while True:
        line = read_line()
        # Ignore chunk extensions
        size_str = line.split(b";", 1)[0].strip()
        try:
            chunk_size = int(size_str, 16)
        except ValueError:
            raise HTTPError(400, "Invalid chunk size format")

        if chunk_size == 0:
            # Final CRLF after the 0 size chunk
            # Note: Trailers are technically allowed here, but per task 
            # we just need to handle the end of body.
            break

        remaining = chunk_size
        while remaining > 0:
            to_read = min(remaining, bufsize)
            data = read(to_read)
            if not data:
                raise HTTPError(400, "Unexpected EOF while reading chunk data")
            yield data
            remaining -= len(data)

        # Each chunk data must be followed by CRLF
        footer = read(2)
        if footer != b"\r\n":
            raise HTTPError(400, "Missing CRLF after chunk data")
```