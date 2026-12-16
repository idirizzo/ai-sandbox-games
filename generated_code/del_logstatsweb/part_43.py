def _norm_ts(raw):
    s = (raw or "").strip()
    if not s: return ""
    s = s.replace("T", " ")
    m = re.match(r"^(\d{4}-\d{2}-\d{2})[ ]?(\d{1,2}:\d{2}(?::\d{2})?)?", s)
    ...
