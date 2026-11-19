```python
import email.utils
import time
import calendar

def parse_date(ims: str):
    try:
        parsed_tuple = email.utils.parsedate_tz(ims)
        if parsed_tuple is None:
            return None
        
        # Convert the 9-item tuple to seconds since epoch (UTC)
        timestamp = calendar.timegm(parsed_tuple[:9])
        
        # If a timezone offset was present (index 9), adjust the timestamp
        if parsed_tuple[9] is not None:
            timestamp -= parsed_tuple[9]
            
        return float(timestamp)
    except (TypeError, ValueError, OverflowError):
        return None
```