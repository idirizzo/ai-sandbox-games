def _hit(board, sq, ddrs, types):
    r, c = divmod(sq, 8)
    for dr, dc in ddrs:
        rr, cc = r + dr, c + dc
        while 0 <= rr < 8 and 0 <= cc < 8:
            p = board[rr*8+cc]
            if p:
                t = p.lower()
                if color(p) == by ...
