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
        signature_part, message_part = data[1:].split('?', 1)
        
        expected_hmac = hmac.new(
            key.encode('utf-8'), 
            message_part.encode('utf-8'), 
            hashlib.sha256
        ).digest()
        
        provided_hmac = base64.b64decode(signature_part)
        
        if not hmac.compare_digest(provided_hmac, expected_hmac):
            return None
            
        decoded_message = base64.b64decode(message_part)
        return pickle.loads(decoded_message)
    except Exception:
        return None
```