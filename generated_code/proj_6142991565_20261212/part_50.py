elif p.lower() == 'r':
        if col == 'w' and f == 63: nr['w'] = nr['w'].replace('K','')
        elif col == 'w' and f == 56: nr['w'] = nr['w'].replace('Q','')
        elif col == 'b' and f == 7: nr['b'] = nr['b'].replace('K','')
        elif col == 'b' and f == 0: nr['b'] = nr['b'].replace('Q','')
    return nb, nep, nr
