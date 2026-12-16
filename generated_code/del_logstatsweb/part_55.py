def build_index(index=None):
    idx = index or LogIndex()
    roots, checked, source = collect_roots()
    idx.roots=roots; idx.checked=checked; idx.source=source
    idx.files={}; idx._by_key={}
    ... walk and parse
    idx.built_at=time.time()
    return idx
