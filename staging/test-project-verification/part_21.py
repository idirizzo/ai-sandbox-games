def gen_moves(board, turn, ep, rights):
    out = []
    def add(f, t): out.append((f, t))
    for i in range(64):
        p = board[i]
        if not p or color(p) != turn: continue
        r, c = divmod(i, 8)
        t = p.lower()
        if t == 'p':
            d = -1 if turn == 'w' else 1
            one = (r + d) * 8 + c
            if not board[one]:
                add(i, one)
                srow = 6 if turn == 'w' else 1
                two = (r + 2*d) * 8 + c
                if r == srow and not board[two]: add(i, two)
            for dc in (-1, 1):
                cc = c + dc
                rr = r + d
                if 0 <= rr < 8 and 0 <= cc < 8:
                    j = rr*8+cc
                    q = board[j]
                    if (q and color(q) != turn) or j == ep: add(i, j)
        elif t == 'n':
            for dr, dc in KNIGHT:
                rr, cc = r+dr, c+dc
                if 0<=rr<8 and 0<=cc<8:
                    q=board[rr*8+cc]
                    if not q or color(q)!=turn: add(i, rr*8+cc)
        elif t == 'k':
            for dr, dc in RAYS: ... same as knight single-step
        else:  # b r q → sliders
            drs = SLASH+CROSS if t!='b' else SLASH
            for dr,dc in drs: walk until blocked
    return out
