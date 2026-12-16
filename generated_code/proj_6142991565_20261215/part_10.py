if len(S["roles"]) == 2 and not started():   # обе стороны заняты — стартуем
    S["turn"] = 0; S["over"] = False; S["t0"] = time.monotonic(); S["status"] = "Ход: Белые"
