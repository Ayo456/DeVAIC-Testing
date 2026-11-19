```python
def auth_basic(check, realm="private", text="Access denied"):
    def decorator(func):
        def wrapper(*args, **kwargs):
            auth = request.auth
            if auth is not None:
                user, password = auth
                if check(user, password):
                    return func(*args, **kwargs)
            
            error = HTTPError(401, text)
            error.add_header("WWW-Authenticate", f'Basic realm="{realm}"')
            return error
        return wrapper
    return decorator
```