role = ""
for k in ROLE_KEYS: if isinstance(obj.get(k), str): role = obj[k]; break
text = ""
for k in TEXT_KEYS:
    v = obj.get(k)
    if isinstance(v, str): text = v; break
    if isinstance(v, list): joined...
