import pickle
import hmac
import hashlib
import base64

def cookie_encode(data, key):
    serialized_data = pickle.dumps(data)
    message = base64.b64encode(serialized_data)
    key_bytes = key.encode('utf-8') if isinstance(key, str) else key
    signature_raw = hmac.new(key_bytes, message, hashlib.sha256).digest()
    signature = base64.b64encode(signature_raw)
    return b'!' + signature + b'?' + message