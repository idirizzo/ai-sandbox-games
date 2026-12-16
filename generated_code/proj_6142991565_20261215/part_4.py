def started():
    return len(S["roles"]) == 2 and not S["over"]

def maybe_start():
    """Обе стороны заняты — партия стартует (ход, таймер и статус сбрасываются)."""
    if len(S["roles"]) < 2 or S.get("ready"): return
    S["ready"] = True
    S["turn"] = 0; S["over"] = False; S["t0"] = time.monotonic(); S["status"] = "Ход: Белые"
