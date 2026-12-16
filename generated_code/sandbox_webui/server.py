"""Sandbox WebUI - Chat POC control panel.

Routes:
    GET  /                -> index.html
    GET  /api/state       -> JSON snapshot (code, logs tail, meta)
    GET  /api/logs        -> JSON log lines with level filter
    POST /api/shutdown    -> graceful server stop

Log pipeline:
    write_log()  -> deque buffer (in-memory) + logs/server.log (disk)
    read_logs()  -> merge of file tail and buffer, deduplicated
"""

from __future__ import annotations

import json
import mimetypes
import os
import re
import threading
import time
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

# --------------------------------------------------------------------------- #
# Paths
# --------------------------------------------------------------------------- #

ROOT: Path = Path(__file__).resolve().parent
INDEX_HTML: Path = ROOT / "index.html"
STATIC_DIR: Path = ROOT / "static"
LOGS_DIR: Path = ROOT / "logs"
SERVER_LOG: Path = LOGS_DIR / "server.log"

# --------------------------------------------------------------------------- #
# Log buffer
# --------------------------------------------------------------------------- #

MAX_BUFFERED_LINES: int = 500
MAX_FILE_BYTES: int = 262_144          # tail size read from disk (256 KiB)
LOG_POLL_INTERVAL_MS: int = 3000       # client polling interval for /api/logs
STATE_POLL_INTERVAL_MS: int = 5000     # client polling interval for /api/state

LEVEL_INFO: str = "INFO"
LEVEL_ERROR: str = "ERROR"

_log_buffer: deque = deque(maxlen=MAX_BUFFERED_LINES)
_log_lock: threading.Lock = threading.Lock()
_static_cache: Dict[str, Tuple[float, int]] = {}


def write_log(message: str, level: str = LEVEL_INFO) -> None:
    """Append a line to the in-memory buffer and persist it on disk."""
    stamp: str = time.strftime("%Y-%m-%d %H:%M:%S")
    clean_level: str = level.upper() if level.upper() in (LEVEL_INFO, LEVEL_ERROR) else LEVEL_INFO
    text: str = f"{stamp} [{clean_level}] {message}".strip()

    with _log_lock:
        _log_buffer.append(text)
        try:
            LOGS_DIR.mkdir(parents=True, exist_ok=True)
            with SERVER_LOG.open("a", encoding="utf-8", errors="replace") as handle:
                handle.write(text + "\n")
        except OSError:
            # Buffer still holds the line even when disk write fails.
            pass


def _read_file_tail(path: Path, limit_bytes: int) -> List[str]:
    """Read up to `limit_bytes` from the end of a file without loading it all."""
    try:
        size: int = path.stat().st_size
    except OSError:
        return []

    if size == 0:
        return []

    chunk: int = min(limit_bytes, size)
    try:
        with path.open("rb") as handle:
            handle.seek(max(0, size - chunk))
            raw: bytes = handle.read(chunk)
    except OSError:
        return []

    lines: List[str] = raw.decode("utf-8", errors="replace").splitlines()
    # Drop the first fragment when we cut through a line boundary.
    if len(raw) > chunk and lines:
        lines = lines[1:] if False else lines
    return [line for line in lines if line.strip()]


def read_logs(level: str = "ALL", limit: int = 500) -> List[str]:
    """Merge the on-disk tail with the live buffer and deduplicate."""
    wanted: str = level.upper()
    max_lines: int = max(1, min(limit, MAX_BUFFERED_LINES))

    file_lines: List[str] = _read_file_tail(SERVER_LOG, MAX_FILE_BYTES)

    with _log_lock:
        buffered: List[str] = list(_log_buffer)

    merged: List[str] = []
    seen: set = set()
    for line in file_lines + buffered:
        if line not in seen:
            seen.add(line)
            merged.append(line)

    # Keep only the newest lines when the merge exceeds the requested cap.
    if len(merged) > max_lines:
        merged = merged[-max_lines:]

    if wanted in (LEVEL_INFO, LEVEL_ERROR):
        pattern: str = re.compile(rf"\[{wanted}\]")
        merged = [line for line in merged if pattern.search(line)]

    return merged


def _log_level_counts(lines: List[str]) -> Dict[str, int]:
    counts: Dict[str, int] = {LEVEL_INFO: 0, LEVEL_ERROR: 0}
    for line in lines:
        if "[ERROR]" in line:
            counts[LEVEL_ERROR] += 1
        elif "[INFO]" in line:
            counts[LEVEL_INFO] += 1
    return counts


# --------------------------------------------------------------------------- #
# Static assets with cache busting
# --------------------------------------------------------------------------- #

def _asset_version(relative_path: str) -> int:
    """mtime-based version so the browser refetches edited CSS/JS."""
    target: Path = (STATIC_DIR / relative_path).resolve()
    try:
        stat_result = target.stat()
    except OSError:
        return 0

    key: str = str(target)
    cached = _static_cache.get(key)
    if cached and abs(cached[0] - stat_result.st_mtime) < 1e-6:
        return cached[1]

    version: int = int(stat_result.st_mtime * 1000)
    _static_cache[key] = (stat_result.st_mtime, version)
    return version


def render_index() -> bytes:
    """Serve index.html with ?v= query strings injected into asset links."""
    try:
        html: str = INDEX_HTML.read_text(encoding="utf-8")
    except OSError:
        return b"<h1>index.html not found</h1>"

    for name in ("app.js", "style.css"):
        version: int = _asset_version(name)
        html = re.sub(
            rf"/static/{re.escape(name)}(\?v=\d+)?\"",
            f"/static/{name}?v={version}\"",
            html,
        )

    return html.encode("utf-8")


def serve_static(relative_path: str) -> Optional[bytes]:
    target: Path = (STATIC_DIR / relative_path).resolve()
    if not str(target).startswith(str(STATIC_DIR.resolve())):
        return None
    try:
        return target.read_bytes()
    except OSError:
        return None


# --------------------------------------------------------------------------- #
# Request handler
# --------------------------------------------------------------------------- #

class Handler(BaseHTTPRequestHandler):
    server_reference: Optional["SandboxServer"] = None
    protocol_version: str = "HTTP/1.1"

    # ---------------- helpers ---------------- #

    def send_bytes(self, payload: bytes, content_type: str) -> None:
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(payload)

    def send_json(self, payload: Dict[str, Any]) -> None:
        raw: bytes = json.dumps(
            payload, ensure_ascii=False, indent=2
        ).encode("utf-8")
        self.send_bytes(raw, "application/json; charset=utf-8")

    # ---------------- routing ---------------- #

    def do_GET(self) -> None:  # noqa: N802 - stdlib signature
        path: str = self.path.split("?", 1)[0] or "/"

        if path == "/":
            self.send_bytes(render_index(), "text/html; charset=utf-8")
            return

        if path == "/api/state":
            self.send_json(self.server_reference.snapshot())
            return

        if path == "/api/logs":
            query: str = self.path.split("?", 1)[1] if "?" in self.path else ""
            params: Dict[str, str] = dict(
                pair.split("=", 1) for pair in query.split("&") if "=" in pair
            )
            level: str = params.get("level", "ALL").upper()
            limit: int = int(params.get("limit", MAX_BUFFERED_LINES))
            lines: List[str] = read_logs(level=level, limit=limit)
            self.send_json(
                {
                    "lines": lines,
                    "count": len(lines),
                    "levels": _log_level_counts(lines),
                    "buffered": len(_log_buffer),
                    "source": str(SERVER_LOG),
                    "generated_at": int(time.time()),
                }
            )
            return

        if path.startswith("/static/"):
            relative: str = path[len("/static/"):]
            asset: Optional[bytes] = serve_static(relative)
            if asset is not None:
                content_type: str = mimetypes.guess_type(relative)[0] or "application/octet-stream"
                self.send_bytes(asset, content_type)
                return

        self.send_response(404)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_POST(self) -> None:  # noqa: N802 - stdlib signature
        path: str = self.path.split("?", 1)[0] or "/"

        if path == "/api/shutdown":
            length: int = int(self.headers.get("Content-Length") or 0)
            if length:
                self.rfile.read(length)
            self.send_json({"ok": True, "message": "shutdown requested"})
            write_log("Shutdown requested from the web panel.", LEVEL_INFO)
            threading.Thread(
                target=self.server_reference.stop_server, daemon=True
            ).start()
            return

        self.send_response(404)
        self.send_header("Content-Length", "0")
        self.end_headers()

    # ---------------- logging ---------------- #

    def log_message(self, fmt: str, *args: Any) -> None:  # noqa: A002
        level: str = LEVEL_ERROR if "[ERROR]" in (fmt % args) else LEVEL_INFO
        write_log(fmt % args, level)


# --------------------------------------------------------------------------- #
# Server wrapper
# --------------------------------------------------------------------------- #

class SandboxServer:
    def __init__(self, host: str = "127.0.0.1", port: int = 24024) -> None:
        self.host: str = host
        self.port: int = port
        self._httpd: Optional[ThreadingHTTPServer] = None

    # ---------------- lifecycle ---------------- #

    def start(self) -> None:
        Handler.server_reference = self
        LOGS_DIR.mkdir(parents=True, exist_ok=True)

        httpd = ThreadingHTTPServer((self.host, self.port), Handler)
        httpd.daemon_threads = True
        self._httpd = httpd

        write_log(f"WebUI listening on http://{self.host}:{self.port}", LEVEL_INFO)
        print(f"[INFO] WebUI listening on http://{self.host}:{self.port}")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            write_log("KeyboardInterrupt received, stopping.", LEVEL_INFO)

    def stop_server(self) -> None:
        if self._httpd is not None:
            self._httpd.shutdown()

    # ---------------- payload ---------------- #

    def snapshot(self) -> Dict[str, Any]:
        lines: List[str] = read_logs(level="ALL", limit=200)
        return {
            "title": "Chat POC",
            "host": self.host,
            "port": self.port,
            "endpoint": f"{self.host}:{self.port}",
            "generated_at": int(time.time()),
            "logs": lines[-40:],
            "log_count": len(lines),
            "levels": _log_level_counts(lines),
            "poll_logs_ms": LOG_POLL_INTERVAL_MS,
            "poll_state_ms": STATE_POLL_INTERVAL_MS,
        }


# --------------------------------------------------------------------------- #
# Entry point
# --------------------------------------------------------------------------- #

def main() -> None:
    host: str = os.environ.get("SANDBOX_HOST", "127.0.0.1")
    port: int = int(os.environ.get("SANDBOX_PORT", "24024"))
    SandboxServer(host=host, port=port).start()


if __name__ == "__main__":
    main()
