def attacked(board, sq, by):
    r, c = divmod(sq, 8)
    pd = 1 if by == 'w' else -1
    for dc in (-1, 1):
        rr, cc = r + pd, c + dc
        if 0 <= rr < 8 and 0 <= cc < 8:
            p = board[rr*8+cc]
            if p and color(p) == by and p.lower() == 'p': return True

    def hit(drs, kinds):
        for dr, dc in drs:
            rr, cc = r + dr, c + dc
            if 0 <= rr < 8 and 0 <= cc < 8:
                p = board[rr*8+cc]
                if p and color(p) == by and p.lower() in kinds: return True
        return False

    def slide(drs, kinds):
        for dr, dc in drs:
            rr, cc = r + dr, c + dc
            while 0 <= rr < 8 and 0 <= cc < 8:
                p = board[rr*8+cc]
                if p: return color(p) == by and p.lower() in kinds
                rr += dr; cc += dc
        return False

    return hit(KNIGHT, ('n',)) or hit(RAYS, ('k',)) or slide(SLASH, ('b','q')) or slide(CROSS, ('r','q'))
