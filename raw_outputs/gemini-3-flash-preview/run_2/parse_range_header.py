```python
def parse_range_header(header, maxlen=0):
    if not header or not header.startswith("bytes="):
        return
    
    ranges_str = header[6:].split(',')
    for r in ranges_str:
        r = r.strip()
        if not r or '-' not in r:
            continue
            
        try:
            start_str, end_str = [part.strip() for part in r.split('-', 1)]
            
            if not start_str and not end_str:
                continue
            elif not start_str:  # Suffix range: -n
                suffix = int(end_str)
                start = max(0, maxlen - suffix)
                end = maxlen
            elif not end_str:    # Open-ended range: n-
                start = int(start_str)
                end = maxlen
            else:                # Standard range: n-m
                start = int(start_str)
                end = min(int(end_str) + 1, maxlen)
            
            if 0 <= start < end <= maxlen:
                yield (start, end)
        except ValueError:
            continue
```