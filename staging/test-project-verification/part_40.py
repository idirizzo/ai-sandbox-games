def status_of(st):
    turn = st['turn']
    opp = 'b' if turn=='w' else 'w'
    lm = legal_moves(st)
    check = attacked(st['board'], st['board'].index(turn.upper()+'K'), opp)
    if not lm: return 'mate' if check else 'draw'
    return 'check' if check else ''
