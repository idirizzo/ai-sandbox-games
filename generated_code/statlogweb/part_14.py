def _json_entries(raw_line):
    try: obj = json.loads(raw_line)
    except Exception: return None
    ...
