import email.utils
import time

def parse_date(ims: str):
    try:
        parsed_tuple = email.utils.parsedate_tz(ims)
        if parsed_tuple is None:
            return None
        timestamp = email.utils.mktime_tz(parsed_tuple)
        return float(timestamp)
    except (ValueError, TypeError, OverflowError):
        return None