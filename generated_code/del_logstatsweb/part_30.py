for dirpath, dirnames, filenames in os.walk(root_dir):
    dirnames[:] = [d for d in dirnames if d.lower() not in _SKIP_DIRS]
    for name in sorted(filenames):
        p = Path(dirpath)/name
        if p.suffix.lower() in suffixes: yield p
