```python
import email.utils
import time
import calendar

def parse_date(ims: str):
    try:
        parsed_tuple = email.utils.parsedate_tz(ims)
        if parsed_tuple is None:
            return None
        
        # Convert the 9-item tuple to seconds since epoch
        # email.utils.mktime_tz handles the timezone offset if present
        return float(email.utils.mktime_tz(parsed_tuple))
    except (TypeError, ValueError, OverflowError):
        return None
```