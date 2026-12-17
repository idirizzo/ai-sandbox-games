def castle_moves(board, turn, rights):
    ks = 60 if turn == 'w' else 4
    p = board[ks]
    if not p or color(p) != turn or p.lower() != 'k': return []
    out = []
    rk = ('R' if turn=='w' else 'r')
    if 'K' in rights[turn] and board[ks+3] == rk and not board[ks+1] and not board[ks+2]:
        out.append((ks, ks+2))
    if 'Q' in rights[turn] and board[ks-4] == rk and not board[ks-1] and not board[ks-2] and not board[ks-3]:
        out.append((ks, ks-2))
    return out
