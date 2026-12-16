def resolve_roots() -> List[Path]:
    env = os.environ.get("LOGSTATS_ROOTS", "").strip()
    candidates: List[Path] = []
    if env:
        for part in env.split(os.pathsep):
            p = Path(part.strip())
            candidates.append(p if p.is_absolute() else BASE_DIR / p)
    else:
        for name in DEFAULT_ROOTS:
            candidates.append(BASE_DIR / name)
    return [p for p in candidates]  # keep all, filter existing later
