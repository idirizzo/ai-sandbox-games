def _norm_ts(raw):
    s = str(raw or "").strip()
    if not s: return ""
    if re.fullmatch(r"\d{9,13}", s):
        try:
            v = int(s); v = v // 1000 if len(s) == 13 else v
            return datetime.fromtimestamp(v).strftime("%Y-%m-%d %H:%M:%S")
        except Exception: return s
    return re.sub(r"\s+", " ", s.replace("T", " ")).strip()
