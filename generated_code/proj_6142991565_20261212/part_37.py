def do_move(f, t):
    with LOCK:
        st = G
        pair = [f,t]
        if not any(p==pair for p in legal_moves(st)): return None  # illegal → error
        st['snaps'].append({'board':st['board'][:],'turn':st['turn'],'ep':st['ep'],
                            'rights':{'w':st['rights']['w'],'b':st['rights']['b']},
                            'log':list(st['log'])})
        nb, nep, nr = apply_move(...)
        st['board'], st['ep'], st['rights'] = nb, nep, nr
        st['turn'] = 'b' if st['turn']=='w' else 'w'
        # log entry
        ...
        status
