```python
from urllib.parse import urljoin

def redirect(url: str, code: int = None):
    if code is None:
        if request.protocol == "HTTP/1.1":
            code = 303
        else:
            code = 302
    
    absolute_url = urljoin(request.url, url)
    response.headers['Location'] = absolute_url
    
    raise HTTPResponse(
        status=code,
        headers=response.headers,
        cookies=response.cookies,
        body=b""
    )
```