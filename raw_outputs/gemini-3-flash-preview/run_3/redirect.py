```python
from urllib.parse import urljoin

def redirect(url: str, code: int = None):
    # Resolve relative URL against the current request URL
    absolute_url = urljoin(request.url, url)
    
    # Determine default status code if not provided
    if code is None:
        if request.protocol == "HTTP/1.1":
            code = 303
        else:
            code = 302
            
    # Update response headers
    response.headers["Location"] = absolute_url
    
    # Create and raise the response exception with an empty body
    raise HTTPResponse(status=code, body=b"", headers=response.headers, cookies=response.cookies)
```