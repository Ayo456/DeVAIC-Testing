```python
import functools

def view(tpl_name, **defaults):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            result = func(*args, **kwargs)
            if result is None:
                return template(tpl_name, **defaults)
            if isinstance(result, dict):
                data = defaults.copy()
                data.update(result)
                return template(tpl_name, **data)
            return result
        return wrapper
    return decorator
```