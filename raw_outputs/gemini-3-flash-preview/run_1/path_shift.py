```python
def path_shift(script_name: str, path_info: str, shift: int = 1):
    if shift == 0:
        return script_name, path_info

    s_segs = [s for s in script_name.split('/') if s]
    p_segs = [s for s in path_info.split('/') if s]
    trailing_slash = path_info.endswith('/') and len(p_segs) > 0

    if shift > 0:
        if len(p_segs) < shift:
            raise AssertionError("Not enough segments in PATH_INFO")
        moved = p_segs[:shift]
        new_s = s_segs + moved
        new_p = p_segs[shift:]
    else:
        abs_shift = abs(shift)
        if len(s_segs) < abs_shift:
            raise AssertionError("Not enough segments in SCRIPT_NAME")
        moved = s_segs[-abs_shift:]
        new_s = s_segs[:-abs_shift]
        new_p = moved + p_segs

    res_s = '/' + '/'.join(new_s)
    res_p = '/' + '/'.join(new_p)
    if trailing_slash and len(new_p) > 0:
        res_p += '/'
        
    return res_s, res_p
```