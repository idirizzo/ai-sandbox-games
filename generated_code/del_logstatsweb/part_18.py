def parse_plain(line):
    s = line.strip()
    ts = ""
    m = TS_HEAD_RE.match(s)
    if m: ts = _norm_ts(m.group("ts")); s = s[m.end():]
    role = ""
    rm = ROLE_HEAD_RE.match(s)
    if rm and rm.group("role"):
        role = normalize_role(rm.group("role"))
        s = s[rm.end():]
    return Entry(ts, role or "text", s.strip())
