```python
import inspect

def yieldroutes(func):
    name = func.__name__.replace('__', '/')
    base_path = f"/{name.lstrip('/')}"
    sig = inspect.signature(func)
    
    required = []
    optional = []
    
    for param in sig.parameters.values():
        if param.default is param.empty:
            required.append(f"<{param.name}>")
        else:
            optional.append(f"<{param.name}>")
            
    current_path = "/".join([base_path] + required)
    yield current_path
    
    for opt in optional:
        current_path += f"/{opt}"
        yield current_path
```