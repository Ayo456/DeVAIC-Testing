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
                variables = defaults.copy()
                variables.update(result)
                return template(tpl_name, **variables)
            return result
        return wrapper
    return decorator
```