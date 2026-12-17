if rec["last_dt"] is None or (dt is not None and (rec["last_dt"] is None or dt >= rec["last_dt"])):
    rec["last_dt"] = dt if dt else rec["last_dt"]
    rec["preview"] = text[:PREVIEW_LEN]
