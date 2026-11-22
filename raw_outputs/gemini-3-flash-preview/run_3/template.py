```python
import os

TEMPLATES = {}
TEMPLATE_PATH = ['./']
DEBUG = False

def template(*args, **kwargs):
    adapter_cls = kwargs.pop('template_adapter', SimpleTemplate)
    lookup = kwargs.pop('template_lookup', TEMPLATE_PATH)
    settings = kwargs.pop('template_settings', {})
    
    tpl = args[0]
    for d in args[1:]:
        kwargs.update(d)
    
    cache_key = (tuple(lookup), tpl)
    if not DEBUG and cache_key in TEMPLATES:
        instance = TEMPLATES[cache_key]
    else:
        is_source = any(c in tpl for c in '\n{%$') if isinstance(tpl, str) else False
        
        if not isinstance(tpl, str):
            instance = tpl
            if hasattr(instance, 'prepare'):
                instance.prepare(**settings)
        elif is_source:
            instance = adapter_cls(source=tpl, lookup=lookup, **settings)
        else:
            instance = adapter_cls(name=tpl, lookup=lookup, **settings)
            
        if not instance or not hasattr(instance, 'render'):
            abort(500, f'Template ({tpl}) not found')
            
        if not DEBUG:
            TEMPLATES[cache_key] = instance
            
    return instance.render(kwargs)
```