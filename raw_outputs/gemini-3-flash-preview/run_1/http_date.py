```python
import datetime
import time
from email.utils import formatdate

def http_date(value):
    if isinstance(value, str):
        return value
    
    if isinstance(value, (int, float)):
        timestamp = value
    elif isinstance(value, time.struct_time):
        timestamp = time.mktime(value) - time.timezone
    elif isinstance(value, (datetime.datetime, datetime.date)):
        if isinstance(value, datetime.date) and not isinstance(value, datetime.datetime):
            value = datetime.datetime.combine(value, datetime.time.min)
        timestamp = value.replace(tzinfo=datetime.timezone.utc).timestamp()
    else:
        raise TypeError("Unsupported type for value")
        
    return formatdate(timestamp, usegmt=True)
```