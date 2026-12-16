def build(self):
    files = {}
    for root in self.roots:
        if root.is_dir():
            for path in sorted(root.rglob("*"), key=...):  # rglob returns dirs too; filter
                if path.is_file() and path.suffix.lower() in suffixes: ...
