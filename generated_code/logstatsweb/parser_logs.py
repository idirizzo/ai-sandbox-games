"""Парсер записей формата HaldiCode.

Структура блока в логе:
    ============================================================================
    [YYYY-MM-DD HH:MM:SS] USER: Имя            |  [YYYY-MM-DD ...] HALDI (Model):
    ----------------------------------------------------------------------------
    текст сообщения...
Извлекаем: время, роль (USER/HALDI), автора и текст.
"""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass
from typing import Dict, List, Optional, Tuple

HEADER_RE = re.compile(
    r"^\s*\[\s*(?P<ts_date>\d{4}-\d{2}-\d{2})[ T](?P<ts_time>\d{1,2}:\d{2}(?::\d{2})?)\s*\]"
    r"\s*(?P<role>USER|HALDI)\b"
    r"(?:\s*\((?P<bracket>[^)]*)\))?"
    r"\s*:?\s*"
    r"(?P<author>.*)$",
)

MIN_SEP_LEN = 8
DEFAULT_AUTHORS = {"USER": "user", "HALDI": "HaldiCode"}


def is_eq(line: str) -> bool:
    """Строка-разделитель из символов '='."""
    stripped = line.strip()
    return len(stripped) >= MIN_SEP_LEN and set(stripped) <= {"="}


def is_dash(line: str) -> bool:
    """Строка-разделитель из символов '-'."""
    stripped = line.strip()
    return len(stripped) >= MIN_SEP_LEN and set(stripped) <= {"-"}


@dataclass
class Message:
    timestamp: str
    role: str
    author: str
    text: str
    file: str = ""
    line_no: int = 0

    def to_dict(self) -> dict:
        return asdict(self)


def _normalize_timestamp(date_part: str, time_part: str) -> str:
    date_part = (date_part or "").strip()
    if not date_part:
        return ""
    parts = [p for p in (time_part or "").split(":") if p]
    if len(parts) == 2:
        clock = f"{parts[0]}:{parts[1]}:00"
    elif len(parts) == 3:
        clock = ":".join(parts)
    else:
        return ""
    return f"{date_part} {clock}"


def _meta_from_match(match: re.Match) -> Dict[str, str]:
    role_raw = (match.group("role") or "").upper()
    bracket = (match.group("bracket") or "").strip()
    tail = (match.group("author") or "").strip()

    if tail:
        author = tail
    elif bracket:
        author = bracket
    else:
        author = DEFAULT_AUTHORS.get(role_raw, role_raw.lower() or "unknown")

    return {
        "timestamp": _normalize_timestamp(match.group("ts_date"), match.group("ts_time")),
        "role": role_raw or "UNKNOWN",
        "author": author,
    }


def split_blocks(lines: List[str]) -> List[List[str]]:
    """Режет файл на блоки по строкам-разделителям '='."""
    blocks: List[List[str]] = []
    current: List[str] = []
    for line in lines:
        if is_eq(line):
            if current:
                blocks.append(current)
                current = []
            continue
        current.append(line)
    if current:
        blocks.append(current)
    return blocks


def parse_text(text: str, source: str = "") -> List[Message]:
    """Разбирает весь текст файла в список сообщений."""
    messages: List[Message] = []
    lines = text.splitlines()

    for block_lines in split_blocks(lines):
        header_idx = [i for i, line in enumerate(block_lines) if HEADER_RE.match(line)]
        if not header_idx:
            continue  # преамбула / служебный блок без заголовка

        for pos, h_index in enumerate(header_idx):
            meta = _meta_from_match(HEADER_RE.match(block_lines[h_index]))
            end = header_idx[pos + 1] if pos + 1 < len(header_idx) else len(block_lines)
            region = block_lines[h_index + 1:end]

            dash_pos = next((j for j, line in enumerate(region) if is_dash(line)), None)
            body_lines = region[dash_pos + 1:] if dash_pos is not None else region
            body = "\n".join(body_lines).strip()

            messages.append(
                Message(
                    timestamp=meta["timestamp"],
                    role=meta["role"],
                    author=meta["author"],
                    text=body,
                    file=source,
                    line_no=h_index + 1,
                )
            )

    return messages


if __name__ == "__main__":
    sample = "\n".join(
        [
            "============================================================================",
            "[2025-01-01 12:34:56] USER: Иван",
            "----------------------------------------------------------------------------",
            "Привет, покажи статистику по логам.",
            "============================================================================",
            "[2025-01-01 12:35:00] HALDI (HaldiCode):",
            "----------------------------------------------------------------------------",
            "Привет! Файлов найдено, считаем сообщения.",
        ]
    )
    for item in parse_text(sample, source="demo.log"):
        print(item)
