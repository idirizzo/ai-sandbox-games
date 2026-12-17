def _pick(obj, keys):
    for k in keys:
        v = obj.get(k)
        if isinstance(v, str) and v.strip(): return v.strip()
        if isinstance(v, (int,float)) : ... skip
    return ""
