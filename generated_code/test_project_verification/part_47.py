def gen_moves(board, turn, ep):
    out = []
    for i in range(64):
        p = board[i]
        if not p or color(p) != turn: continue
        r, c = divmod(i, 8)
        t = p.lower()
        if t == 'p':
            d = -1 if turn == 'w' else 1
            one = (r+d)*8 + c
            if not board[one]:
                out.append((i, one))
                two = (r+2*d)*8 + c
                if r == (6 if turn=='w' else 1) and not board[two]: out.append((i, two))
            for dc in (-1, 1):
                rr, cc = r+d, c+dc
                if 0 <= rr < 8 and 0 <= cc < 8:
                    j = rr*8 + cc
                    q = board[j]
                    if (q and color(q) != turn) or j == ep: out.append((i, j))
        elif t in ('n', 'k'):
            drs = KNIGHT if t == 'n' else RAYS
            for dr, dc in drs:
                rr, cc = r+dr, c+dc
                if 0 <= rr < 8 and 0 <= cc < 8:
                    q = board[rr*8+cc]
                    if not q or color(q) != turn: out.append((i, rr*8+cc))
        else:
            drs = SLASH + CROSS if t == 'q' else (SLASH if t == 'b' else CROSS)
            for dr, dc in drs:
                rr, cc = r+dr, c+dc
                while 0 <= rr < 8 and 0 <= cc < 8:
                    j = rr*8+cc
                    q = board[j]
                    if not q or color(q) != turn: out.append((i, j))
                    if q: break
                    rr += dr; cc += dc
    return out
