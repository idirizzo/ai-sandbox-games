nr = {'w': rights['w'], 'b': rights['b']}
    if p.lower() == 'k': nr[col] = ''
    if p.lower() == 'r':
        if col=='w' and f==63: nr['w']=nr['w'].replace('K','')
        elif col=='w' and f==56: nr['w']=nr['w'].replace('Q','')
        ... black: 7 / 0
