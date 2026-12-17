newp = p
    if p.lower() == 'p' and divmod(t, 8)[0] == endrow:
        newp = ('Q' if col == 'w' else 'q')
    nb[t] = newp
    nb[f] = ''
    # en passant capture
    nep = -1
    if p.lower() == 'p':
        fr, fc = divmod(f, 8); tr, tc = divmod(t, 8)
        if abs(tr - fr) == 2:   # double step
            nep = (f + t) // 2   # square behind f...
