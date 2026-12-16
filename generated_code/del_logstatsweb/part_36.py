def _suffixes():
    raw = os.environ.get("LOGSTATS_SUFFIXES", "") or ""
    parts = [s.strip().lower() for s in re.split(r"[;,\s]+", raw) if s.strip()]
    out=[]
    for s in parts:
        if not s.startswith("."): s = "." + s
        if s not in out: out.append(s)
    return tuple(out) or DEFAULT_SUFFIXES
