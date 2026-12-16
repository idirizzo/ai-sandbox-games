def touch(cid):
    """Вход в лобби..."""
    if not cid: return None
    S["seen"][cid] = time.monotonic()
    return S["roles"].get(cid)
