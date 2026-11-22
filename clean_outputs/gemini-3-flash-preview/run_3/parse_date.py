import email.utils
import time
import calendar

def parse_date(ims: str):
    try:
        parsed_tuple = email.utils.parsedate_tz(ims)
        if parsed_tuple is None:
            return None
        return float(email.utils.mktime_tz(parsed_tuple))
    except (TypeError, ValueError, OverflowError):
        return None