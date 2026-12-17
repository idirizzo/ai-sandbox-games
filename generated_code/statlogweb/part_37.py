def parse_entries(raw_bytes):
    text = raw_bytes.decode("utf-8", errors="replace")
    entries=[]; counts={}; errors=0
    last=None
    for line in text.splitlines():
        s = line.strip()
        if not s: continue
        entry = None
        if s[0] in "{[" or '"':  # likely JSON
            entry = parse_json_line(s)
            if entry is None and errors < ... : 
        if entry is None:
            entry = parse_plain_line(s)
        ...
