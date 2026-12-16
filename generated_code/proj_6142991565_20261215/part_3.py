def started():
    return len(S["roles"]) == 2 and not S["over"]

def start_game():
    """Обе стороны заняты — стартуем партию."""
    S["ready"] = True
    S["turn"] = 0; S["over"] = False; S["t0"] = time.monotonic(); S["status"] = "Ход: Белые"
