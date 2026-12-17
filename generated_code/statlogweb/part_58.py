def human_bytes(n):
    units = ["B","KB","MB","GB"]
    v = float(n); i=0
    while v >= 1024 and i < len(units)-1: v/=1024; i+=1
    return ("%.1f" if ... )
