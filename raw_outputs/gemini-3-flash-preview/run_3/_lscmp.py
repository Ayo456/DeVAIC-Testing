```python
import hmac

def _lscmp(a, b):
    if isinstance(a, str) and isinstance(b, str):
        a = a.encode('utf-8')
        b = b.encode('utf-8')
    return hmac.compare_digest(a, b)
```