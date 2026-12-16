#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""logstatsweb - local dashboard for ai-sandbox log directories (stdlib only)."""

from __future__ import annotations

import argparse
import json
import os
import sys
import threading
import time
import webbrowser
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

APP_NAME = "logstatsweb"
VERSION = "1.0.0"
DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8765
MAX_ANCESTORS = 4
AUTO_ROOT_NAMES = ("chat_logs", "code_logs")
FALLBACK_ROOTS = (r"D:\Projects\ai-sandbox\chat_logs", r"D:\Projects\ai-sandbox\code_logs")
SKIP_DIRS = {"__pycache__", ".venv", "venv", "node_modules", ".git", ".idea"}
LOG_SUFFIXES = {".log", ".jsonl", ".ndjson", ".txt", ".err", ".out"}
TAIL_BLOCK = 64 * 1024

ROOTS: list[dict] = []


# ==================== console helpers ====================

def configure_streams() -> None:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


def iso(ts) -> str:
    try:
        return datetime.fromtimestamp(float(ts)).strftime("%Y-%m-%d %H:%M:%S")
    except (OSError, ValueError, TypeError):
        return "-"


# ==================== root resolution ====================

def script_dir() -> Path:
    return Path(__file__).resolve().parent


def _entry(path: Path, source: str) -> dict:
    parent = path.parent.name or str(path.parent)
    return {"name": path.name or str(path), "parent": parent, "source": source, "path": path}


def discover_roots() -> list[dict]:
    found: dict[str, dict] = {}
    start = script_dir()
    ancestors = [start, *list(start.parents)[:MAX_ANCESTORS]]

    for ancestor in ancestors:
        candidates = list(AUTO_ROOT_NAMES)
        try:
            children = sorted(p.name for p in ancestor.iterdir() if p.is_dir())
        except OSError:
            children = []
        for name in children:
            if name.endswith("_logs") or name == "logs":
                candidates.append(name)
        for name in candidates:
            target = ancestor / name
            if target.is_dir():
                key = str(target).lower()
                if key not in found:
                    found[key] = _entry(target, "auto")

    if found:
        return sorted(found.values(), key=lambda e: (e["parent"], e["name"]))

    result: list[dict] = []
    for raw in FALLBACK_ROOTS:
        target = Path(raw)
        if target.is_dir():
            result.append(_entry(target, "fallback"))
    return result


def resolve_roots(cli_roots: list[str]) -> tuple[list[dict], str]:
    explicit: list[str] = []
    for raw in cli_roots:
        explicit.extend(p.strip() for p in raw.split(",") if p.strip())

    env_value = os.environ.get("LOGSTATS_ROOTS", "")
    source = "cli"
    if not explicit and env_value.strip():
        explicit.extend(p.strip() for p in env_value.split(",") if p.strip())
        source = "env"

    if explicit:
        entries: list[dict] = []
        seen: set[str] = set()
        for raw in explicit:
            target = Path(raw).expanduser()
            key = str(target).lower()
            if key not in seen and target.is_dir():
                seen.add(key)
                entries.append(_entry(target, source))
        return entries, source

    return discover_roots(), "auto"


# ==================== scanning ====================

def count_lines(path: Path) -> int:
    try:
        total = 0
        with open(path, "rb") as handle:
            while True:
                block = handle.read(TAIL_BLOCK)
                if not block:
                    break
                total += block.count(b"\n")
        return total + 1
    except OSError:
        return 0


def scan_dir(root: Path, limit: int = 24) -> dict:
    files: list[dict] = []
    dirs_seen = 0

    for current, dirnames, filenames in os.walk(root):
        keep: list[str] = []
        for name in dirnames:
            if name in SKIP_DIRS or name.startswith("."):
                continue
            keep.append(name)
        dirnames[:] = keep
        dirs_seen += 1

        for filename in filenames:
            ext = Path(filename).suffix.lower()
            if ext not in LOG_SUFFIXES:
                continue
            target = Path(current) / filename
            try:
                size = target.stat().st_size
                mtime = target.stat().st_mtime
            except OSError:
                continue
            files.append({
                "name": filename,
                "path": str(target),
                "size": size,
                "lines": count_lines(target),
                "mtime": mtime,
                "mtime_iso": iso(mtime),
            })

    files.sort(key=lambda item: item["mtime"], reverse=True)
    newest = max((item["mtime"] for item in files), default=0.0)

    return {
        "name": root.name or str(root),
        "parent": root.parent.name or str(root.parent),
        "path": str(root),
        "dirs_seen": dirs_seen,
        "file_count": len(files),
        "total_bytes": sum(item["size"] for item in files),
        "total_lines": sum(item["lines"] for item in files),
        "newest_ts": newest,
        "newest_iso": iso(newest) if newest else "-",
        "files": files[:limit],
    }


def build_stats() -> dict:
    started = time.time()
    blocks = [scan_dir(Path(entry["path"])) for entry in ROOTS]
    newest = max((block["newest_ts"] for block in blocks), default=0.0)

    return {
        "app": APP_NAME,
        "version": VERSION,
        "generated_iso": iso(time.time()),
        "elapsed_ms": int((time.time() - started) * 1000),
        "roots_count": len(ROOTS),
        "files_total": sum(block["file_count"] for block in blocks),
        "bytes_total": sum(block["total_bytes"] for block in blocks),
        "lines_total": sum(block["total_lines"] for block in blocks),
        "newest_iso": iso(newest) if newest else "-",
        "blocks": blocks,
    }


# ==================== html ====================

INDEX_HTML = """<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>logstatsweb</title>
<style>
  *{box-sizing:border-box}
  body{margin:0;font-family:"Segoe UI",system-ui,sans-serif;color:#e6edf3;
       background:radial-gradient(1200px 600px at 20% -10%,#1b2a4a,#0b1020 60%);min-height:100vh}
  header{padding:28px 32px 8px}
  h1{margin:0;font-size:26px;letter-spacing:.3px}
  .sub{color:#8b95a7;margin-top:6px;font-size:13px}
  .grid{display:flex;flex-wrap:wrap;gap:14px;padding:18px 32px}
  .card{min-width:210px;background:linear-gradient(160deg,#1a2740,#131b2e);
        border:1px solid #26334d;border-radius:16px;padding:18px;box-shadow:0 10px 30px rgba(0,0,0,.35)}
  .card h2{margin:0;font-size:17px}
  .card .meta{color:#8b95a7;font-size:12px;margin-top:4px;line-height:1.5}
  .kpi{display:flex;gap:26px;padding:0 32px 20px;flex-wrap:wrap}
  table{width:100%;border-collapse:collapse;font-size:13px}
  td,th{padding:7px 10px;border-bottom:1px solid #1f2a40;text-align:left}
  th{color:#8b95a7;font-weight:600}
  .wrap{margin:0 32px 40px;background:#111a2c;border:1px solid #26334d;border-radius:16px;overflow:hidden}
  code{color:#9ecbff}
  .pill{display:inline-block;padding:2px 9px;border-radius:999px;font-size:11px;
        background:#20304a;color:#9ecbff;margin-left:8px}
</style>
</head>
<body>
<header>
  <h1>logstatsweb<span class="pill" id="host">...</span></h1>
  <div class="sub" id="meta">загрузка…</div>
</header>
<div class="kpi" id="kpis"></div>
<div class="grid" id="cards"></div>
<div class="wrap"><table><thead><tr><th>Файл</th><th>Каталог</th><th>Строк</th><th>Размер</th><th>Изменён</th></tr></thead>
<tbody id="rows"></tbody></table></div>
<script>
const fmt=n=>(n||0).toLocaleString("ru-RU");
function kpi(label,value){return `<div class="card"><h2>${fmt(value)}</h2><div class="meta">${label}</div></div>`}
async function load(){
  const r=await fetch("/api/stats");const d=await r.json();
  document.getElementById("host").textContent=d.version;
  document.getElementById("meta").textContent=`обновлено ${d.generated_iso} · roots: ${d.roots_count} · ${d.elapsed_ms} мс`;
  document.getElementById("kpis").innerHTML=
    kpi("файлов",d.files_total)+kpi("строк",d.lines_total)+kpi("байт",d.bytes_total)+`<div class="card"><h2>${d.newest_iso}</h2><div class="meta">последний лог</div></div>`;
  document.getElementById("cards").innerHTML=d.blocks.map(b=>
    `<div class="card"><h2>${b.name}<span class="pill">${b.parent}</span></h2>
     <div class="meta">${b.file_count} файлов · ${fmt(b.total_lines)} строк<br>${b.newest_iso}</div></div>`).join("");
  const rows=[];d.blocks.forEach(b=>b.files.forEach(f=>rows.push(
    `<tr><td><code>${f.name}</code></td><td>${b.parent}/${b.name}</td><td>${fmt(f.lines)}</td>
     <td>${fmt(Math.round(f.size/1024))} КБ</td><td>${f.mtime_iso}</td></tr>`)));
  document.getElementById("rows").innerHTML=rows.join("")||`<tr><td colspan="5">нет логов</td></tr>`;
}
load();setInterval(load,10000);
</script>
</body>
</html>
"""


# ==================== http ====================

class Handler(BaseHTTPRequestHandler):
    server_version = "logstatsweb/1.0"

    def log_message(self, fmt, *args) -> None:
        sys.stdout.write(f"[http] {self.address_string()} {fmt % args}\n")

    def _send(self, payload: bytes, kind: str) -> None:
        ctype = "application/json; charset=utf-8" if kind == "json" else f"{kind}; charset=utf-8"
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        route = parsed.path or "/"
        query = parse_qs(parsed.query)
        try:
            if route == "/":
                self._send(INDEX_HTML.encode("utf-8"), "html")
            elif route == "/api/stats":
                limit = int(query.get("limit", ["0"])[0] or 0)
                data = build_stats()
                if limit > 0:
                    for block in data["blocks"]:
                        block["files"] = block["files"][:limit]
                self._send(json.dumps(data, ensure_ascii=False).encode("utf-8"), "json")
            elif route == "/favicon.ico":
                self.send_response(204)
                self.end_headers()
            else:
                self.send_response(404)
                self.send_header("Content-Length", "0")
                self.end_headers()
        except (BrokenPipeError, ConnectionResetError):
            pass


# ==================== entry point ====================

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog=APP_NAME, description="Local log statistics dashboard.")
    parser.add_argument("--host", default=os.environ.get("LOGSTATS_HOST", DEFAULT_HOST))
    parser.add_argument("--port", type=int, default=int(os.environ.get("LOGSTATS_PORT") or DEFAULT_PORT))
    parser.add_argument("--roots", action="append", default=[], help="Comma separated log roots.")
    parser.add_argument("--print-roots", action="store_true", help="List resolved roots and exit.")
    parser.add_argument("--no-browser", action="store_true")
    return parser.parse_args()


def main() -> int:
    configure_streams()
    args = parse_args()

    global ROOTS
    entries, source = resolve_roots(args.roots)
    ROOTS = entries

    if args.print_roots:
        print(f"[{APP_NAME}] roots ({source})")
        for entry in ROOTS:
            print(f"  - {entry['path']}   [{entry['parent']}/{entry['name']}] via {entry['source']}")
        if not ROOTS:
            print("  (none resolved)")
        return 0

    port = args.port if 1 <= args.port <= 65535 else DEFAULT_PORT
    server = ThreadingHTTPServer((args.host, port), Handler)
    server.daemon_threads = True
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    url = f"http://{args.host}:{port}/"
    print(f"[{APP_NAME}] {VERSION} listening on {url}")
    print(f"[{APP_NAME}] roots: {len(ROOTS)} ({source})")
    for entry in ROOTS:
        print(f"  - {entry['path']}")

    if not args.no_browser and threading.current_thread() is threading.main_thread():
        try:
            webbrowser.open(url)
        except Exception:
            pass

    try:
        while thread.is_alive():
            time.sleep(0.5)
    except KeyboardInterrupt:
        print(f"\n[{APP_NAME}] stopping...")
    finally:
        server.shutdown()
        server.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
