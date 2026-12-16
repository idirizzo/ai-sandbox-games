"""Сканирование папки логов и сбор статистики.

ROOT зашит жёстко в LOG_ROOT (без зависимости от LOGSTATS_ROOTS).
Рекурсивный обход всех .log и .txt, чтение utf-8 с errors="replace".
"""

from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path
from typing import Dict, Iterable, Iterator, List, Tuple

from parser_logs import Message, parse_text

LOG_ROOT = r"D:\Projects\ai-sandbox\chat_logs"
EXTENSIONS = (".log", ".txt")
MAX_FILE_SIZE = 64 * 1024 * 1024  # 64 МБ, чтобы POC не падал на гигантских логах


def iter_log_files(root: str = LOG_ROOT) -> Iterator[Path]:
    """Рекурсивный обход .log/.txt, отсортированный по регистронезависимому пути."""
    root_path = Path(root)
    if not root_path.exists():
        return iter([])

    found: List[Tuple[str, Path]] = []
    for path in root_path.rglob("*"):
        if not path.is_file():
            continue
        if path.suffix.lower() not in EXTENSIONS:
            continue
        try:
            rel = os.path.relpath(str(path), str(root_path))
        except ValueError:  # разные тома
            rel = str(path)
        found.append((rel.lower(), path))

    found.sort(key=lambda item: item[0])
    for _, p in found:
        yield p


def scan_file(path: Path, root: str = LOG_ROOT) -> Tuple[dict, List[Message]]:
    """Читает один файл и возвращает (метаданные_файла, список сообщений)."""
    root_path = Path(root)
    rel = os.path.relpath(str(path), str(root_path)).replace("\\", "/")
    try:
        stat = path.stat()
    except OSError as exc:
        return {"rel_path": rel, "name": path.name, "size_bytes": 0,
                "mtime": "", "error": str(exc) or "stat error"}, []

    meta = {
        "rel_path": rel,
        "name": path.name,
        "size_bytes": stat.st_size,
        "mtime": datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M:%S"),
        "error": None,
    }

    if stat.st_size > MAX_FILE_SIZE:
        meta["error"] = f"file too large ({stat.st_size} bytes)"
        return meta, []

    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        meta["error"] = str(exc) or "read error"
        return meta, []

    messages = parse_text(text, source=rel)
    for msg in messages:
        msg.file = rel
    return meta, messages


def _sort_key(msg: Message):
    ts = msg.timestamp or ""
    return (ts if ts else "0000-00-00 00:00:00", msg.file, msg.line_no)


def build_stats(root: str = LOG_ROOT) -> dict:
    """Полный снимок статистики для /api/stats."""
    files_meta: List[dict] = []
    all_messages: List[Message] = []

    for path in iter_log_files(root):
        meta, messages = scan_file(path, root=root)
        meta["messages"] = len(messages)
        stamps = [m.timestamp for m in messages if m.timestamp]
        meta["last_ts"] = max(stamps) if stamps else ""
        files_meta.append(meta)
        all_messages.extend(messages)

    ordered = sorted(all_messages, key=_sort_key)

    roles: Dict[str, int] = {"USER": 0, "HALDI": 0}
    role_authors: Dict[str, Dict[str, int]] = {"USER": {}, "HALDI": {}}
    for msg in ordered:
        role = (msg.role or "UNKNOWN").upper()
        if role not in roles:
            roles[role] = 0
            role_authors.setdefault(role, {})
        roles[role] += 1
        author = msg.author or ("HaldiCode" if role == "HALDI" else "user")
        role_authors[role][author] = role_authors[role].get(author, 0) + 1

    stamps_all = [m.timestamp for m in ordered if m.timestamp]
    last_ts = max(stamps_all) if stamps_all else ""

    last_record = None
    for msg in reversed(ordered):
        if msg.timestamp:
            last_record = {
                "timestamp": msg.timestamp,
                "role": msg.role,
                "author": msg.author,
                "file": msg.file,
                "text": (msg.text[:240] + ("..." if len(msg.text) > 240 else "")),
            }
            break

    recent = [m.to_dict() for m in ordered[-20:]]
    recent.reverse()  # самые свежие сверху

    files_with_messages = sum(1 for f in files_meta if f["messages"] > 0)
    errors = [f for f in files_meta if f.get("error")]

    return {
        "root": root,
        "scanned_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "file_count": len(files_meta),
        "message_count": len(ordered),
        "files_with_messages": files_with_messages,
        "empty_files": len(files_meta) - files_with_messages,
        "error_files": len(errors),
        "last_record": last_record,
        "last_ts": last_ts,
        "roles": roles,
        "role_authors": role_authors,
        "files": [
            {k: v for k, v in f.items() if k != "error"} | {"error": f.get("error")}
            for f in files_meta
        ],
        "recent": recent,
    }


if __name__ == "__main__":
    import json

    print(json.dumps(build_stats(), ensure_ascii=False, indent=2)[:4000])
