def apply_move(board, turn, ep, rights, f, t):
    p = board[f]; col = color(p)
    nb = board[:]
    tr, tc = divmod(t, 8)
    newp = p
    if p.lower() == 'p' and tr == (0 if col=='w' else 7):
        newp = ('Q' if col=='w' else 'q')
    nb[t] = newp; nb[f] = ''
    nep = -1
    fr, fc = divmod(f, 8)
    if p.lower() == 'p':
        if abs(tr-fr) == 2 and fc == tc:
            nep = (f + t)//2
        elif t == ep:
            nb[ep + (8 if col=='w' else -8)] = ''
    nr = {'w': rights['w'], 'b': rights['b']}
    if p.lower() == 'k':
        nr[col] = ''
        if abs(t-f) == 2:   # рокада: перенести ладью
            rook = f + 3 if t > f else f - 4
            nb[t + (1 if t > f else -1)] = board[rook]
            nb[rook] = ''
    elif p.lower() == 'r':
        k = {'w': (63, 56), 'b': (7, 0)}[col]   # hmm tuple lookup
