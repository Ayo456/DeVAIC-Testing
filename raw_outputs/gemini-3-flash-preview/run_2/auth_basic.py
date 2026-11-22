```python
def auth_basic(check, realm="private", text="Access denied"):
    def decorator(f):
        def wrapper(*args, **kwargs):
            auth = request.auth
            if auth is not None:
                user, password = auth
                if check(user, password):
                    return f(*args, **kwargs)
            
            err = HTTPError(401, text)
            err.add_header("WWW-Authenticate", f'Basic realm="{realm}"')
            return err
        return wrapper
    return decorator
```