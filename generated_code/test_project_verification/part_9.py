def attacked(board, sq, by):  # is square sq attacked by side 'by'
    r,c=divmod(sq,8)
    # pawns
    pd = 1 if by=='w' else -1   # white pawn attacks upward (dr=-1), so attacker of sq at row r+c...
