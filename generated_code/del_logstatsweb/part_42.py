def norm_role(token):
    t = (token or "").strip().lower()
    if not t: return "text"
    for word in re.split(r"[^a-z0-9_]+", t):
        if word in USER_TOKENS: return "user"
        if word in BOT_TOKENS: return "assistant"
    if t in ("system","info","debug"): return "system"
    return t[:24] or "text"
