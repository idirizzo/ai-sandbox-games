KNIGHT = [(-2,-1),(-2,1),(-1,-2),(-1,2),(1,-2),(1,2),(2,-1),(2,-2)]
SLASH = [(-1,-1),(-1,1),(1,-1),(1,1)]
CROSS = [(-1,0),(1,0),(0,-1),(0,1)]

def color(p): return 'w' if p.isupper() else 'b'

def attacked(board, sq, by):
    r, c = divmod(sq, 8)
    pd = 1 if by == 'w' else -1
    for dc in (-1, 1):
        rr, cc = r + pd, c + dc
        if 0 <= rr < 8 and 0 <= cc < 8:
            p = board[rr*8+cc]
            if p and color(p) == by and p.lower() == 'p': return True
    for dr, dc in KNIGHT:
        ...
