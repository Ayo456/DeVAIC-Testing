from urllib.parse import urljoin

def redirect(url: str, code: int=None):
    absolute_url = urljoin(request.url, url)
    if code is None:
        if request.protocol == 'HTTP/1.1':
            code = 303
        else:
            code = 302
    response.status_code = code
    response.headers['Location'] = absolute_url
    response.body = b''
    raise HTTPResponse(response)