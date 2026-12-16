def resolve_roots():
    checked = []
    source = None
    candidates = []
    env_raw = os.environ.get("LOGSTATS_ROOTS", "")
    if env_raw.strip():
        candidates = _split_paths(env_raw)
        source = "env:LOGSTATS_ROOTS"
    roots_file = APP_DIR / "roots.txt"
    if not candidates and roots_file.exists():
        try: lines...
        candidates = ...
        source = f"file:{roots_file}"
    home = os.environ.get("LOGSTATS_HOME") or str(DEFAULT_HOME)
    if not candidates:
        candidates = [str((Path(home)/n)) for n in ROOT_NAMES]
        source = "home:" + home
    # fallback BASE_DIR when nothing found and no explicit source?
