```python
def parse_range_header(header, maxlen=0):
    if not header or not header.startswith("bytes=") or maxlen <= 0:
        return

    ranges_str = header[6:].split(',')
    for r in ranges_str:
        r = r.strip()
        if not r or '-' not in r:
            continue
        
        try:
            start_str, end_str = [part.strip() for part in r.split('-', 1)]
            
            if not start_str and end_str:
                # Suffix byte range: -n
                n = int(end_str)
                start = max(0, maxlen - n)
                end = maxlen
            elif start_str and not end_str:
                # Range with no end: start-
                start = int(start_str)
                end = maxlen
            elif start_str and end_str:
                # Range with start and end: start-end
                start = int(start_str)
                end = min(int(end_str) + 1, maxlen)
            else:
                continue

            if 0 <= start < end <= maxlen:
                yield (start, end)
        except ValueError:
            continue
```