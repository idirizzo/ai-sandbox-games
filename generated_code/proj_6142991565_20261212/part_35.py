def do_move(f, t):
    with LOCK:
        turn = G['turn']
        legal = legal_moves(G)  # dict-based?
