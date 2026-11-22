```python
import os
import mimetypes
import time
from email.utils import formatdate, parsedate_to_datetime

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
        try:
            ims_dt = parsedate_to_datetime(ims).timestamp()
            if lm_time <= ims_dt:
                headers['Date'] = formatdate(time.time(), usegmt=True)
                return HTTPResponse(status=304, **headers)
        except (ValueError, TypeError):
            pass

    start, end = 0, size - 1
    status = 200
    range_header = request.environ.get('HTTP_RANGE')
    if range_header and range_header.startswith('bytes='):
        try:
            ranges = range_header.split('=')[1].split(',')
            r_start, r_end = ranges[0].split('-')
            r_start = int(r_start) if r_start else 0
            r_end = int(r_end) if r_end else size - 1
            if r_start >= size or r_start > r_end:
                return HTTPError(416, "Requested Range Not Satisfiable")
            start, end = r_start, min(r_end, size - 1)
            status = 206
            headers['Content-Range'] = f'bytes {start}-{end}/{size}'
        except (ValueError, IndexError):
            pass

    content_length = end - start + 1
    headers['Content-Length'] = str(content_length)

    if request.method == 'HEAD':
        return HTTPResponse(body='', status=status, **headers)

    try:
        fp = open(filepath, 'rb')
        if status == 206:
            fp.seek(start)
            class RangeWrapper:
                def __init__(self, f, length):
                    self.f, self.remaining = f, length
                def __iter__(self):
                    while self.remaining > 0:
                        chunk = self.f.read(min(8192, self.remaining))
                        if not chunk: break
                        self.remaining -= len(chunk)
                        yield chunk
                    self.f.close()
            body = RangeWrapper(fp, content_length)
        else:
            body = fp
        return HTTPResponse(body=body, status=status, **headers)
    except OSError:
        return HTTPError(403, "File not readable.")
```