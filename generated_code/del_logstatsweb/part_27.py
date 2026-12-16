def resolve_roots():
    checked = []
    source = None
    raws, src = _candidates_from_env()
    if not raws:
        raws, src2 = _candidates_from_file()
        src = src2 or src
    if not raws:
        home = os.environ.get("LOGSTATS_HOME") or str(DEFAULT_HOME)
        raws = [str(Path(home) / n) for n in ROOT_NAMES]
        src = f"home:{home}"
    source = src or "default"
    primary = [_normalize_candidate(r) for r in raws]
    # dedupe preserving order
    seen=set(); ordered=[]
    for p in primary:
        key = str(p).lower()
        if key not in seen: seen.add(key); ordered.append(p)
    found = []
    fallback_used = False
    for p in ordered:
        status = _status_of(p)   # "dir" | "file" | "missing"
        checked.append({"path": str(p), "source": source, "status": status})
        if status in ("dir","file"): found.append((p,status))
    if not found:
        fb = [BASE_DIR/n for n in ROOT_NAMES] + [APP_DIR/n for n in ROOT_NAMES]
        # dedupe against ordered
        for p in fb:
            key=str(p).lower()
            if any(key==str(x).lower() for x in ordered): continue
            status=_status_of(p)
            checked.append({"path": str(p), "source":"fallback:BASE_DIR","status":status})
            if status in ("dir","file"): found.append((p,status))
        fallback_used = True  # hmm only when none found initially
    ...
