for dc in (-1,1):
        rr,cc=r+pd,c+dc
        if 0<=rr<8 and 0<=cc<8:
            p=board[rr*8+cc]
            if p and p.lower()=='p' and same_color(p,by): return True
    # knights
    for dr,dc in KNIGHT: ... t=='n'
    # king adjacent
    for rays... t=='k'
    # sliders: bishop dirs for 'b','q'; rook dirs for 'r','q'
