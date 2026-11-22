```python
import pickle
import hmac
import hashlib
import base64

def cookie_encode(data, key):
    # Serialize and base64 encode the data
    serialized_data = pickle.dumps(data)
    message = base64.b64encode(serialized_data)
    
    # Compute HMAC-SHA256 signature and base64 encode it
    key_bytes = key.encode('utf-8') if isinstance(key, str) else key
    signature_raw = hmac.new(key_bytes, message, hashlib.sha256).digest()
    signature = base64.b64encode(signature_raw)
    
    # Return formatted bytes
    return b'!' + signature + b'?' + message
```