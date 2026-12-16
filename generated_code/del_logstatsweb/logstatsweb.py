# ---- отправка ответа ----------------------------------------------------
    def _send(self, status: int, content_type: str, body: bytes) -> None:
        try:
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass  # клиент закрыл соединение — не критично

    def _send_json(self, status: int, payload: dict) -> None:
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self._send(status, "application/json; charset=utf-8", raw)

    # ---- маршруты -----------------------------------------------------------
    def do_GET(self) -> None:
        url = urlparse(self.path)
        path = url.path or "/"
        query = parse_qs(url.query)

        try:
            if path == "/":
                html_path = INDEX_HTML_PATH
                if not html_path.exists():
                    self._send(500, "text/plain; charset=utf-8",
                               ("index.html не найден рядом со скриптом: %s"
                                % str(html_path)).encode("utf-8"))
                    return
                body = html_path.read_bytes()
                self._send(200, "text/html; charset=utf-8", body)

            elif path == "/api/stats":
                force = (query.get("refresh") or [""])[0] in ("1", "true", "yes")
                stats = get_stats(force=force)
                self._send_json(200, stats)

            elif path == "/api/health":
                self._send_json(200, {"ok": True, "root": LOGS_ROOT})

            else:
                self._send(404, "text/plain; charset=utf-8",
                           b"404 Not Found")
        except OSError as exc:
            self._send_json(500, {"error": str(exc)})

    # ---- тихий лог ----------------------------------------------------------
    def log_message(self, fmt, *args) -> None:
        sys.stderr.write("%s %s\n" % (self.address_string(), fmt % args))


# -------------------------------------------------------------------- main ---
def open_browser(url: str, delay: float = 1.0) -> None:
    time.sleep(delay)
    try:
        webbrowser.open(url)
    except Exception:
        pass


def main() -> int:
    ap = argparse.ArgumentParser(description="Web-статистика по логам чата")
    ap.add_argument("--host", default=HOST)
    ap.add_argument("--port", type=int, default=PORT)
    ap.add_argument("--no-browser", action="store_true")
    args = ap.parse_args()

    root = Path(LOGS_ROOT)
    print("=" * 70)
    print("LogStatsWeb POC")
    print("  корень логов : %s" % LOGS_ROOT)
    print("  адрес        : http://%s:%d/" % (args.host, args.port))
    print("  index.html   : %s (%s)" % (INDEX_HTML_PATH.name,
                                        "найден" if INDEX_HTML_PATH.exists() else "НЕТ"))
    print("=" * 70)

    if not root.exists():
        print("[!] Папка логов не найдена — страница отдаст пустой набор.")
    else:
        stats = get_stats(force=True)
        print("[+] Файлов: %d | Сообщений: %d | Последняя запись: %s" % (
            stats["files_total"], stats["messages_total"],
            stats["last_timestamp"] or "-"))

    server = ThreadingHTTPServer((args.host, args.port), StatsHandler)
    server.daemon_threads = True

    if not args.no_browser:
        threading.Thread(
            target=open_browser,
            args=("http://%s:%d/" % (args.host, args.port), 1.0),
            daemon=True,
        ).start()

    try:
        print("[+] Сервер запущен. Ctrl+C — остановка.")
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[*] Остановка...")
    finally:
        server.server_close()
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
