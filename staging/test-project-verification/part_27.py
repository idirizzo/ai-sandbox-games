if abs(tr - fr) == 2 and fc == tc:
            nep = (f + t) // 2
        elif p.lower()=='p' and t == ep:   # en passant capture
            nb[ep + (-8 if col=='w' else 8)] = ''
