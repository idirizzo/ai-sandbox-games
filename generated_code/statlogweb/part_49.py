@dataclass
class FileStat:
    path: Path
    root: str
    name: str
    size: int
    mtime: str
    entries: list = field(default_factory=list)
    counts: dict = field(default_factory=dict)
    truncated: bool = False
    parse_errors: int = 0
    @property def messages(self): return len(self.entries)
