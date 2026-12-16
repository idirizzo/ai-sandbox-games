elif typ == "side" and not started():
    side = str(body.get("side") or "")
    if side in ("white", "black"):
        owner = next((c for c, r in S["roles"].items() if r == side), None)
        old = S["roles"].get(cid)
        if owner is None or owner == cid:
            ...take...
