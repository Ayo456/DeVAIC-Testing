```python
import hmac
import hashlib
import base64
import pickle

def cookie_decode(data, key):
    if isinstance(data, bytes):
        try:
            data = data.decode('utf-8')
        except UnicodeDecodeError:
            return None
            
    if not data.startswith('!') or '?' not in data:
        return None
    
    try:
        signature_b64, message_b64 = data[1:].split('?', 1)
        
        expected_sig = hmac.new(
            key.encode('utf-8'),
            message_b64.encode('utf-8'),
            hashlib.sha256
        ).digest()
        
        actual_sig = base64.b64decode(signature_b64)
        
        if not hmac.compare_digest(actual_sig, expected_sig):
            return None
            
        decoded_payload = base64.b64decode(message_b64)
        return pickle.loads(decoded_payload)
    except Exception:
        return None
```