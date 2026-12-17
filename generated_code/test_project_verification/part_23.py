def legal_moves(st):
    res = []
    for f, t in gen + castle:
        # apply on copy
        nb = st.board[:]
        ...apply_move(nb, st, f, t)  # mutates copy's ep/rights? 
        if attacked(nb, king_sq_of(turn), opp): continue
        res.append((f,t))
