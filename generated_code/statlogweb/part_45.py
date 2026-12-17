def parse_json_line(line):
    try: obj = json.loads(line)
    except Exception: return None
    if isinstance(obj, list):
        # list of messages -> take first dict with text? 
        parts=[]; role=""
        for item in obj:
            if isinstance(item, dict):
                r=_pick_role(item); t=_pick_text(item)
                ...
