d = -1 if turn=='w' else 1
one = (r+d)*8+c
if not board[one]: 
    add(i, one)
    startrow = 6 if turn=='w' else 1
    two=(r+2*d)*8+c
    if r==startrow and not board[two]: add(i,two)
for dc in (-1,1):
    j=(r+d)*8+(c+dc)
    if 0<=j<64 ... need file check: c+dc within 0..7
