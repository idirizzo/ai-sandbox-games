def legal(st):
    turn = st['turn']; opp = 'b' if turn=='w' else 'w'
    out=[]
    for f,t in gen_moves(...) + castle_moves(...):
        nb, nep, nr = apply_move(...)
        ksq = nb.index?
