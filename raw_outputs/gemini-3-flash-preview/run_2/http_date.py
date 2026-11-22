```python
import datetime
import time
from email.utils import formatdate

def http_date(value):
    if isinstance(value, str):
        return value
    
    if isinstance(value, (int, float)):
        timestamp = value
    elif isinstance(value, datetime.datetime):
        timestamp = value.timestamp()
    elif isinstance(value, datetime.date):
        timestamp = time.mktime(value.timetuple())
    elif isinstance(value, time.struct_time):
        timestamp = time.mktime(value)
    else:
        raise TypeError("Unsupported type for http_date")
        
    return formatdate(timestamp, usegmt=True)
```