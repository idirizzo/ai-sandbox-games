class LogIndex:
    def __init__(self):
        self.roots=[]; self.checked=[]; self.source=""; self.files={}; self._by_key={}; self.built_at=time.time()
    def resolve_roots(self): ... (module-level function then assign)
    def build(self): ...
