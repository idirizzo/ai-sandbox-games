def resolve_roots():
    checked = []
    source, raw_candidates = ...
    primary = [Path(p) for p in candidates]  # normalized
    found = [p for p in primary if p.is_dir()]
    fallback = [BASE_DIR/n for n in ROOT_NAMES] + [APP_DIR/n ...]?
