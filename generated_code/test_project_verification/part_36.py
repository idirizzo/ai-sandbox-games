def legal_moves(st):
    turn = st['turn']; opp='b' if turn=='w' else 'w'
    cand = gen_moves(st['board'], turn, st['ep'], st['rights']) + castle_moves(...)
    out=[]
    for f,t in cand:
        nb, nep, nr = apply_move(st['board'], turn, st['ep'], st['rights'], f, t)
        ks = nb.index(turn.upper()+'K')
        if attacked(nb, ks, opp): continue
        mid = f+1 if t>f else f-1
        if abs(t-f)==2 and attacked(st['board'], mid, opp): continue
        out.append((f,t))
    return out
