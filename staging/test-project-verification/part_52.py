def do_move(f, t):
    with LOCK:
        st = G
        if not any(a == f and b == t for a, b in legal_moves(st)): return None
        st['snaps'].append({'board': st['board'][:], 'turn': st['turn'], 'ep': st['ep'],
                            'rights': dict(st['rights']), 'log': list(st['log'])})
        nb, nep, nr = apply_move(st['board'], st['turn'], st['ep'], st['rights'], f, t)
        p = st['board'][f]
        note = sqname(f) + '→' + sqname(t)  # or castle
        ...
