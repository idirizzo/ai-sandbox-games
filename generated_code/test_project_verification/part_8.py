def castle_moves(board, turn):
    ks = 60 if turn=='w' else 4
    rights = castling[turn]
    res=[]
    # K side
    rook = ks+3
    if 'K' in rights and board[rook]==('R' if turn=='w' else 'r'):
        k1,k2=ks+1,ks+2
        if not board[k1] and not board[k2]:
            res.append((ks,k2))  # target square king moves to; also mark castled
    ...
