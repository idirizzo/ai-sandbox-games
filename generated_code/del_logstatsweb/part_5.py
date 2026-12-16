@dataclass Entry: ts, role, text
@dataclass FileStat: path, rel_path, root_name, size, mtime, entries(list), counts dict, truncated bool, parse_errors int
