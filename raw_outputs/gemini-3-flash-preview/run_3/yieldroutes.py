```python
import inspect

def yieldroutes(func):
    name = func.__name__.replace('__', '/')
    base_path = f"/{name.lstrip('/')}"
    sig = inspect.signature(func)
    
    required = []
    optional = []
    
    for param_name, param in sig.parameters.items():
        if param.default is inspect.Parameter.empty:
            required.append(param_name)
        else:
            optional.append(param_name)
            
    current_path = base_path
    for req in required:
        current_path += f"/<{req}>"
    
    yield current_path
    
    for opt in optional:
        current_path += f"/<{opt}>"
        yield current_path
```