def _split_paths(raw: str) -> list[str]:
    raw = (raw or "").strip()
    if not raw: return []
    chunks = re.split(r"(?:;|\n|\||,)+", raw.replace("\\", "/"))  # hmm backslash replacement breaks nothing? paths with / are fine on Windows.
