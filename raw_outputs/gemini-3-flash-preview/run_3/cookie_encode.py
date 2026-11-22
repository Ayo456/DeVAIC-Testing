```python
import pickle
import hmac
import hashlib
import base64

def cookie_encode(data, key):
    # Serialize the data and base64 encode it to form the message
    serialized_data = pickle.dumps(data)
    message = base64.b64encode(serialized_data)
    
    # Compute HMAC-SHA256 signature and base64 encode it
    key_bytes = key.encode('utf-8') if isinstance(key, str) else key
    signature_raw = hmac.new(key_bytes, message, hashlib.sha256).digest()
    signature = base64.b64encode(signature_raw)
    
    # Return the formatted bytes object
    return b'!' + signature + b'?' + message
```