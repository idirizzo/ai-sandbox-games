k = turn.upper()+'K'
        ks = nb.index(k)  # list.index works
        if attacked(nb, ks, opp): continue
        if abs(t-f)==2 and (f+1 if t>f else f-1) is intermediate:
            mid = f + 1 if t > f else f - 1
            if attacked(st['board'], mid, opp): continue
        out.append((f,t))
    return out
