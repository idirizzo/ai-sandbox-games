def find(self, raw):
    if not raw: return None
    p = Path(unquote(raw)).resolve()  # hmm resolve on nonexistent raises? No, resolve(strict=False) default in py3.6+ non-strict
    key = str(p).lower()
    hit = self._by_key.get(key)
    if hit: return hit
    # try relative to any root
    for root in self.roots:
        if root.is_dir():
            try: rel = p.relative_to(root.resolve())
            except Exception: continue
            ...
