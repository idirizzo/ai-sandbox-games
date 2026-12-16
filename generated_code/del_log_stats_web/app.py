# -*- coding: utf-8 -*-
"""
DIMAlog_stats_web - local web viewer for bot logs with per-user dialogs.

Scans chat_logs / code_logs, aggregates statistics and per-user message counts,
serves a dark dashboard (clickable user cards) plus server-rendered dialog pages.

Routes:
  /            -> dashboard HTML
  /api/stats   -> JSON snapshot (files, summary, users)
  /dialog      -> one user's conversation (query params: user, src)

Stdlib only: http.server, json, html, re, socket, pathlib.
"""

import html
import json
import os
import re
import socket
import sys
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

# ---------------------------------------------------------------- config ---
CHAT_ROOT = r"D:\Projects\ai-sandbox\chat_logs"
CODE_ROOT = r"D:\Projects\ai-sandbox\code_logs"

PORT_START = 8010
PORT_END = 8030
ALLOWED_EXT = {".log", ".jsonl", ".txt"}

# Guard for very large logs: only this many lines are parsed per file.
MAX_PARSE_LINES = 4000

USER_KEYS = ("user", "username", "from", "author", "sender", "name")
TEXT_KEYS = ("text", "message", "content", "msg", "value")
TIME_KEYS = ("date", "time", "timestamp", "datetime", "created_at")

NAME_RE = re.compile(r"^([A-Za-z0-9_\-]{1,32})\s*:\s*(.*)$")
BRACKET_TS_RE = re.compile(r"^\[([^\]]*)\]\s*(.*)$")
DATE_TOKEN_RE = re.compile(r"^\d{4}-\d{2}-\d{2}")
STEM_RE = re.compile(r"^[A-Za-z0-9_\-]{1,32}$")

PORT = PORT_START


# ------------------------------------------------------------- scanning ---
def human_size(num_bytes):
    """Return a readable size string for bytes."""
    if num_bytes is None:
        return "0 B"
    units = ["B", "KB", "MB", "GB"]
    value = float(num_bytes)
    idx = 0
    while abs(value) >= 1024.0 and idx < len(units) - 1:
        value /= 1024.0
        idx += 1
    if idx == 0:
        return "%d %s" % (int(value), units[idx])
    return "%.2f %s" % (value, units[idx])


def count_lines(path):
    """Count lines of a file using chunked reads. Returns None on error."""
    try:
        total = 0
        with open(path, "rb") as fh:
            while True:
                chunk = fh.read(1024 * 1024)
                if not chunk:
                    break
                total += chunk.count(b"\n")
        return total + 1
    except OSError:
        return None


def scan_root(root, source):
    """Recursively scan one root folder. Returns (files_list, warnings)."""
    files = []
    warnings = []
    base = Path(root)

    if not base.exists():
        warnings.append("Root not found: %s" % str(base))
        return files, warnings

    for entry in base.rglob("*"):
        try:
            if not entry.is_file():
                continue
            if entry.suffix.lower() not in ALLOWED_EXT:
                continue
            size = os.path.getsize(entry)
            mtime = datetime.fromtimestamp(os.path.getmtime(entry))
            files.append(
                {
                    "name": entry.name,
                    "stem": entry.stem,
                    "path": str(entry),
                    "source": source,
                    "size_bytes": int(size),
                    "lines": count_lines(str(entry)),
                    "mtime": mtime.strftime("%Y-%m-%d %H:%M"),
                    "_ts": os.path.getmtime(entry),
                }
            )
        except OSError:
            continue

    return files, warnings


def read_head(path, limit=MAX_PARSE_LINES):
    """Read up to `limit` lines from a file (utf-8, errors replaced)."""
    out = []
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            for idx, line in enumerate(fh):
                if idx >= limit:
                    break
                out.append(line.rstrip("\n"))
    except OSError:
        return []
    return out


# --------------------------------------------------------------- parsing ---
def parse_json_line(line):
    """Parse one JSONL dict line. Returns {'name','text','ts'} or None."""
    try:
        obj = json.loads(line)
    except (ValueError, TypeError):
        return None
    if not isinstance(obj, dict):
        return None

    name = ""
    for key in USER_KEYS:
        val = obj.get(key)
        if isinstance(val, str) and val.strip():
            name = val.strip()
            break
        if isinstance(val, (int, float)) and not isinstance(val, bool):
            name = str(val)
            break

    text = ""
    for key in TEXT_KEYS:
        val = obj.get(key)
        if isinstance(val, str):
            text = val
            break
        if isinstance(val, dict) and isinstance(val.get("text"), str):
            text = val["text"]
            break

    ts = ""
    for key in TIME_KEYS:
        val = obj.get(key)
        if isinstance(val, (str, int, float)) and not isinstance(val, bool):
            ts = str(val)
            break

    return {"name": name, "text": text, "ts": ts}


def parse_text_line(line):
    """Parse '[ts] name: text', 'date time name: text' or 'name: text'.

    Returns {'name','text','ts'} or None.
    """
    body = line.strip()
    if not body:
        return None

    ts = ""
    m = BRACKET_TS_RE.match(body)
    if m:
        ts = (m.group(1) or "").strip()
        body = m.group(2).strip()
    else:
        parts = body.split(" ", 2)
        if len(parts) >= 3 and DATE_TOKEN_RE.match(parts[0]):
            ts = (parts[0] + " " + parts[1]).strip()
            body = parts[2].strip()

    m = NAME_RE.match(body)
    if not m:
        return None

    name = m.group(1).strip()
    text = m.group(2)
    if len(name) < 2 or len(name) > 32:
        return None
    return {"name": name, "text": text, "ts": ts}


def parse_line(line):
    """Try JSONL first, then plain text. Returns dict or None."""
    rec = parse_json_line(line)
    if rec is not None:
        return rec
    return parse_text_line(line)


# --------------------------------------------------------------- users -----
def blank_user(name, source):
    """Fresh user record used by the aggregation step."""
    return {
        "name": name,
        "source": source,
        "messages": 0,
        "files": [],
        "last_ts": "",
        "from_file": False,
    }


def add_ref(entry, file_info):
    """Register a file inside a user record (no duplicates)."""
    ref = {
        "path": file_info["path"],
        "name": file_info["name"],
        "size_bytes": file_info["size_bytes"],
    }
    for existing in entry["files"]:
        if existing["path"] == ref["path"]:
            return
    entry["files"].append(ref)


def collect_users(files):
    """Aggregate per-user message counts across all scanned files.

    Primary source: user fields inside JSONL / 'name:' text lines.
    Fallback: the whole file belongs to the user named by its stem.
    """
    users = {}

    for f in files:
        lines = read_head(f["path"], MAX_PARSE_LINES)
        found_inside = False

        for line in lines:
            rec = parse_line(line)
            if rec is None:
                continue
            name = (rec.get("name") or "").strip()
            text = (rec.get("text") or "").strip()
            if not name and not text:
                continue
            if not name:
                # no user field in this record -> resolved by fallback below
                continue

            found_inside = True
            key = (f["source"], name)
            entry = users.get(key)
            if entry is None:
                entry = blank_user(name, f["source"])
                users[key] = entry

            entry["messages"] += 1
            add_ref(entry, f)
            stamp = str(rec.get("ts") or "").strip()
            if stamp and stamp > entry["last_ts"]:
                entry["last_ts"] = stamp

        if found_inside:
            continue

⚠️ Ответ достиг лимита 16384 токенов — напиши «продолжи», чтобы получить остаток.
