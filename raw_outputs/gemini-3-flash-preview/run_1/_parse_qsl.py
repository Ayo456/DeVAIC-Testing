```python
import urllib.parse

def _parse_qsl(qs: str):
    r = []
    for name_value in qs.split('&'):
        if not name_value:
            continue
        nv = name_value.split('=', 1)
        if len(nv) == 2:
            name = nv[0].replace('+', ' ')
            value = nv[1].replace('+', ' ')
            r.append((urllib.parse.unquote(name), urllib.parse.unquote(value)))
        else:
            name = nv[0].replace('+', ' ')
            r.append((urllib.parse.unquote(name), ''))
    return r
```