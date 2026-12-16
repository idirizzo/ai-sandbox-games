def started():
    return len(S["roles"]) == 2 and not S["over"]

def maybe_start():
    if len(S["roles"]) < 2 or S.get("ready"): return
    ...
