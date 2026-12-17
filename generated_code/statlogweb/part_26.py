def _candidates_from_env():
    raw = os.environ.get("LOGSTATS_ROOTS", "")
    return [p for p in (_split_paths(raw))], ("env:LOGSTATS_ROOTS" if raw.strip() else None)

def _candidates_from_file():
    path = APP_DIR / "roots.txt"
    if not path.is_file(): return [], None
    out = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        s = line.strip()
        if not s or s.startswith("#"): continue
        s = s.split(" #", 1)[0].strip()   # inline comments
        if not s: continue
        out.append(s)
    return out, f"file:{path}"
