def castle_moves(board, turn, ep, rights):
    ks = 60 if turn == 'w' else 4
    rk = board[ks]
    if not rk or color(rk) != turn or rk.lower() != 'k': return []
    res = []
    rook_k = ks + 3; rook_q = ks - 4
    rchar = 'R' if turn == 'w' else 'r'
    # K-side
    if 'K' in rights[turn] and board[rook_k] == rchar and not board[ks+1] and not board[ks+2]:
        res.append((ks, ks+2))
    if 'Q' in rights[turn] and board[rook_q] == rchar and not board[ks-1] and not board[ks-2] and not board[ks-3]:
        res.append((ks, ks-2))
    return res
