import urllib.parse

def _parse_qsl(qs: str):
    if not qs:
        return []
    result = []
    segments = [s for s in qs.split('&') if s]
    for segment in segments:
        if '=' in segment:
            name, value = segment.split('=', 1)
        else:
            name, value = (segment, '')
        name = name.replace('+', ' ')
        value = value.replace('+', ' ')
        decoded_name = urllib.parse.unquote(name)
        decoded_value = urllib.parse.unquote(value)
        result.append((decoded_name, decoded_value))
    return result