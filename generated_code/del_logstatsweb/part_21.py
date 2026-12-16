def parse_ts(value):
    if not value: return None
    s = str(value).strip()
    # numeric epoch
    try: float(s) → datetime.fromtimestamp(v, tz=utc) if len digits>9? 
    for fmt in ("%Y-%m-%d %H:%M:%S","%Y-%m-%dT%H:%M:%S","%Y-%m-%dT%H:%M:%S.%f","%Y-%m-%d %H:%M","%Y-%m-%d","%d.%m.%Y %H:%M:%S"):
        try: return datetime.strptime(s, fmt) ... 
    # ISO with offset via fromisoformat
