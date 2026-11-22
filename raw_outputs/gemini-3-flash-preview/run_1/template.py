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
    for arg in args[1:]:
        if isinstance(arg, dict):
            kwargs.update(arg)
            
    cache_key = (tuple(lookup), tpl)
    if not DEBUG and cache_key in TEMPLATES:
        adapter = TEMPLATES[cache_key]
    else:
        if isinstance(tpl, str):
            if any(c in tpl for c in ('\n', '{', '%', '$')):
                adapter = adapter_cls(source=tpl, lookup=lookup, **settings)
            else:
                adapter = adapter_cls(name=tpl, lookup=lookup, **settings)
        else:
            adapter = tpl
            if hasattr(adapter, 'prepare'):
                adapter.prepare(**settings)
        
        if not adapter:
            abort(500, f'Template ({tpl}) not found')
        
        if not DEBUG:
            TEMPLATES[cache_key] = adapter

    return adapter.render(kwargs)
```