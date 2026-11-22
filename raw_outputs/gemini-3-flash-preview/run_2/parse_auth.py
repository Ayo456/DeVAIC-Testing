```python
import base64

def parse_auth(header: str):
    try:
        parts = header.split(None, 1)
        if len(parts) != 2:
            return None
        
        scheme, credentials = parts
        if scheme.lower() != 'basic':
            return None
        
        decoded_bytes = base64.b64decode(credentials)
        decoded_str = decoded_bytes.decode('utf-8')
        
        if ':' not in decoded_str:
            return None
            
        user, password = decoded_str.split(':', 1)
        return (user, password)
    except Exception:
        return None
```