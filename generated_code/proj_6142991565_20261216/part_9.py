for dc in (-1, 1):
        rr, cc = r+d, c+dc
        if free(rr, cc) and bd[rr*8+cc]: out.append(rr*8+cc)
    return out
