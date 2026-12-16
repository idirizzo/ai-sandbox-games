def read_tail(path):
    size = path.stat().st_size  (guard)
    if size <= MAX_FILE_BYTES: data = path.read_bytes()
    else: with open(path,"rb") as f: f.seek(max(0, size - MAX_FILE_BYTES)); data = f.read()
