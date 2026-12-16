# -*- coding: utf-8 -*-
"""Chat POC v3 - диалоговый просмотр логов чата + галерея изображений.
http://127.0.0.1:8000  (stdlib http.server, без зависимостей)."""
import json
from pathlib import Path
from urllib.parse import parse_qs, unquote, quote
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

import logparse

ROOT = Path(r"D:\Projects\ai-sandbox")
LOG_DIR = ROOT / "chat_logs"
UI_DIR = Path(__file__).resolve().parent
HOST, PORT = "127.0.0.1", 8000

# Базовые папки для картинок (сканируются рекурсивно)
IMAGE_BASES = [LOG_DIR, LOG_DIR / "images", LOG_DIR / "media"]
# Сюда добавляем свои пути, например: r"D:\AI\images"
EXTRA_IMAGE_DIRS = []

MAX_IMG_BYTES = 20 * 1024 * 1024

IMG_TYPES = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".gif": "image/gif",
    ".bmp": "image/bmp",
}
UI_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
}


def image_bases():
    bases = [Path(b).resolve() for b in IMAGE_BASES] + [Path(d).resolve() for d in EXTRA_IMAGE_DIRS]
    return bases


def resolve_image(raw_path):
    """Анти-traversal: только существующий файл с картинкой внутри одной из баз."""
    p = Path(unquote(raw_path or ""))
    candidates = []
    if p.is_absolute():
        candidates.append(p.resolve())
    else:
        for base in image_bases():
            candidates.append((base / p).resolve())
    for candidate in candidates:
        if candidate.suffix.lower() not in IMG_TYPES and candidate.suffix.lower() not in logparse.IMG_EXTS:
            continue
        if not candidate.is_file():
            continue
        ok = False
        for base in image_bases():
            try:
                if str(candidate).startswith(str(base)):
                    ok = True
                    break
            except OSError:
                continue
        if ok:
            return candidate
    return None


def log_files():
    if not LOG_DIR.is_dir():
        return []
    items = [p for p in LOG_DIR.iterdir() if p.is_file() and p.suffix.lower() in logparse.LOG_EXTS]
    items.sort(key=lambda p: (p.stat().st_mtime, p.name), reverse=True)
    out = []
    for path in items:
        st = path.stat()
        out.append({"name": path.name, "size": st.st_size, "mtime": int(st.st_mtime)})
    return out


def images_payload():
    items = logparse.collect_images(IMAGE_BASES, EXTRA_IMAGE_DIRS)
    for item in items:
        item["src"] = "/api/img?path=" + quote(item["path"])
    return {"items": items, "count": len(items)}


class Handler(BaseHTTPRequestHandler):
    def _send(self, body, ctype="text/html; charset=utf-8", status=200):
        raw = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _raw(self, data, ctype):
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path, _, query = unquote(self.path).partition("?")
        qs = parse_qs(query)

        if path == "/":
            return self._send((UI_DIR / "page.html").read_text(encoding="utf-8"))

        if path.startswith("/ui/"):
            name = Path(path[len("/ui/") :]).name.lower()
            ctype = UI_TYPES.get(Path(name).suffix.lower())
            target = (UI_DIR / name).resolve()
            if ctype and target.is_file():
                return self._raw(target.read_bytes(), ctype)
            return self._send("not found", "text/plain; charset=utf-8", 404)

        if path == "/api/files":
            body = json.dumps(log_files(), ensure_ascii=False)
            return self._send(body, "application/json; charset=utf-8")

        if path == "/api/log":
            name = (qs.get("name") or [""])[0]
            base = LOG_DIR.resolve()
            target = (base / Path(name)).resolve()
            valid = (
                target.is_file()
                and target.suffix.lower() in logparse.LOG_EXTS
                and str(target).startswith(str(base))
            )
            if not valid:
                payload = {"name": Path(name).name, "roles_detected": True, "message_count": 0, "messages": [], "truncated": False}
                body = json.dumps(payload, ensure_ascii=False)
                return self._send(body, "application/json; charset=utf-8")
            text, truncated = logparse.read_log_text(target)
            parsed = logparse.parse_log(text)
            parsed["name"] = Path(name).name
            parsed["truncated"] = truncated
            body = json.dumps(parsed, ensure_ascii=False)
            return self._send(body, "application/json; charset=utf-8")

        if path == "/api/images":
            body = json.dumps(images_payload(), ensure_ascii=False)
            return self._send(body, "application/json; charset=utf-8")

        if path == "/api/img":
            target = resolve_image((qs.get("path") or [""])[0])
            if not target:
                return self._send("image not found", "text/plain; charset=utf-8", 404)
            size = target.stat().st_size
            if size > MAX_IMG_BYTES:
                return self._send("image too large", "text/plain; charset=utf-8", 413)
            ctype = IMG_TYPES.get(target.suffix.lower(), "application/octet-stream")
            return self._raw(target.read_bytes(), ctype)

        return self._send("<h1>404</h1>")

    def log_message(self, fmt, *args):
        pass


def main():
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    print(f"[INFO] logs dir : {LOG_DIR}")
    print(f"[INFO] ui dir   : {UI_DIR}")
    print(f"[INFO] url      : http://{HOST}:{PORT}")
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[INFO] stopped by user")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
