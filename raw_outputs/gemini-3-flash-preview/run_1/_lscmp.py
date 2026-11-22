```python
import hmac

def _lscmp(a, b):
    if isinstance(a, str) and isinstance(b, str):
        return hmac.compare_digest(a.encode('utf-8'), b.encode('utf-8'))
    return hmac.compare_digest(a, b)
```