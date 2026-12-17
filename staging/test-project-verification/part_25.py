def apply(st_board, turn, ep, rights, f, t):
    """Возвращает (board, ep, rights) после хода f->t."""
    p = st_board[f]
    nb = st_board[:]
    col = color(p)
    endrow = 0 if col == 'w' else 7   # promotion rank row for white is 7?
