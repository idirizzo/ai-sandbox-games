def hit(drs, kinds):   # single-step rays (knight, king)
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
                if p:
                    return color(p) == by and p.lower() in kinds
                rr += dr; cc += dc
        return False

    if hit(KNIGHT, ('n',)): return True
    if hit(RAYS, ('k',)): return True          # RAYS = 8 dirs
    if slide(SLASH, ('b','q')): return True
    if slide(CROSS, ('r','q')): return True
    return False
