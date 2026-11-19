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
        size_part = line.split(b";", 1)[0].strip()
        try:
            size = int(size_part, 16)
        except ValueError:
            raise HTTPError(400, "Invalid chunk size hex")

        if size == 0:
            # Final CRLF after the 0 chunk is handled by the protocol or ignored here
            # as per standard chunked parsing, but we must consume the trailing CRLF
            # of the 0 size line which read_line already did.
            break

        remaining = size
        while remaining > 0:
            to_read = min(remaining, bufsize)
            data = read(to_read)
            if not data:
                raise HTTPError(400, "Unexpected EOF while reading chunk data")
            yield data
            remaining -= len(data)

        trailer_crlf = read(2)
        if trailer_crlf != b"\r\n":
            raise HTTPError(400, "Missing CRLF after chunk data")
```