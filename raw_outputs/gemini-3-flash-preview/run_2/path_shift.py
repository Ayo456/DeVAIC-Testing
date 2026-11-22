```python
def path_shift(script_name: str, path_info: str, shift: int = 1):
    if shift == 0:
        return script_name, path_info

    s_segs = [s for s in script_name.split('/') if s]
    p_segs = [p for p in path_info.split('/') if p]
    p_trailing = path_info.endswith('/') and len(p_segs) > 0

    if shift > 0:
        assert len(p_segs) >= shift, "Not enough segments in PATH_INFO"
        moved = p_segs[:shift]
        new_s_segs = s_segs + moved
        new_p_segs = p_segs[shift:]
    else:
        abs_shift = abs(shift)
        assert len(s_segs) >= abs_shift, "Not enough segments in SCRIPT_NAME"
        moved = s_segs[-abs_shift:]
        new_s_segs = s_segs[:-abs_shift]
        new_p_segs = moved + p_segs

    new_script_name = '/' + '/'.join(new_s_segs)
    
    new_p_str = '/'.join(new_p_segs)
    if not new_p_segs:
        new_path_info = '/'
    else:
        new_path_info = '/' + new_p_str + ('/' if p_trailing else '')
        
    return new_script_name, new_path_info
```