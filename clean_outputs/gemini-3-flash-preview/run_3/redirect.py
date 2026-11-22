from urllib.parse import urljoin

def redirect(url: str, code: int=None):
    absolute_url = urljoin(request.url, url)
    if code is None:
        if request.protocol == 'HTTP/1.1':
            code = 303
        else:
            code = 302
    response.headers['Location'] = absolute_url
    raise HTTPResponse(status=code, body=b'', headers=response.headers, cookies=response.cookies)