@dataclass
class Entry: ts:str; role:str; text:str
@dataclass
class FileStat:
    path: Path
    root: str
    size: int
    mtime: datetime|None
    entries: list[Entry]
    counts: dict[str,int]
    truncated: bool
    parse_errors: int
