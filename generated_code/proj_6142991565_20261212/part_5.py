def moves(board, turn, ep):
    out=[]
    for i,sq in enumerate(board):
        p=sq
        if not p or (p=='') : continue
        col = 'w' if p.isupper() else 'b'
        if col!=turn: continue
        r,c=divmod(i,8)
        t=p.lower()
        if t=='p':
            d = -1 if turn=='w' else 1   # white moves to lower rank?
