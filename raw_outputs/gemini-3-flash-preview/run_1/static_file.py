```python
import os
import mimetypes
import time
from email.utils import formatdate, parsedate_tz, mktime_tz

def static_file(filename, root, mimetype='auto', download=False, charset='UTF-8'):
    root = os.path.abspath(root) + os.sep
    filename = filename.strip('/\\')
    filepath = os.path.abspath(os.path.join(root, filename))

    if not filepath.startswith(root):
        return HTTPError(403, "Access denied.")
    if not os.path.exists(filepath) or not os.path.isfile(filepath):
        return HTTPError(404, "File does not exist.")
    if not os.access(filepath, os.R_OK):
        return HTTPError(403, "File not readable.")

    stats = os.stat(filepath)
    lm_time = int(stats.st_mtime)
    lm_date = formatdate(lm_time, usegmt=True)
    size = stats.st_size

    headers = {
        'Last-Modified': lm_date,
        'Accept-Ranges': 'bytes'
    }

    if mimetype == 'auto':
        mimetype, encoding = mimetypes.guess_type(filepath)
        if encoding:
            headers['Content-Encoding'] = encoding
    
    if mimetype:
        if mimetype.startswith('text/') and charset and 'charset' not in mimetype:
            mimetype += f'; charset={charset}'
        headers['Content-Type'] = mimetype

    if download:
        dl_name = download if isinstance(download, str) else filename
        headers['Content-Disposition'] = f'attachment; filename="{os.path.basename(dl_name)}"'

    ims = request.environ.get('HTTP_IF_MODIFIED_SINCE')
    if ims:
        ims_ts = mktime_tz(parsedate_tz(ims.split(';')[0]))
        if ims_ts is not None and ims_ts >= lm_time:
            headers['Date'] = formatdate(time.time(), usegmt=True)
            return HTTPResponse('', status=304, **headers)

    body = b'' if request.method == 'HEAD' else open(filepath, 'rb')
    
    range_header = request.environ.get('HTTP_RANGE')
    if range_header and range_header.startswith('bytes='):
        try:
            ranges = range_header.split('=')[1].split(',')
            start, end = ranges[0].split('-')
            start = int(start) if start else 0
            end = int(end) if end else size - 1
            if start >= size or start > end:
                raise ValueError()
            end = min(end, size - 1)
            content_length = end - start + 1
            headers['Content-Range'] = f'bytes {start}-{end}/{size}'
            headers['Content-Length'] = str(content_length)
            if hasattr(body, 'seek'):
                body.seek(start)
                # Note: In a real framework, the body wrapper would handle the limit.
                # For this implementation, we assume the response object handles file-like objects.
            return HTTPResponse(body, status=206, **headers)
        except (ValueError, IndexError):
            if hasattr(body, 'close'): body.close()
            return HTTPError(416, "Requested Range Not Satisfiable")

    headers['Content-Length'] = str(size)
    return HTTPResponse(body, status=200, **headers)
```