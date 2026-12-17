def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    no_browser = "--no-browser" in argv or os.environ.get("LOGSTATS_NO_BROWSER") == "1"
    global _INDEX
    roots = resolve_roots()
    _INDEX = LogIndex(roots)
    _INDEX.refresh(force=True)
    handler = Handler
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    url = f"http://{HOST}:{PORT}/"
    print(...)
    if not no_browser: try webbrowser.open(url) except Exception: pass
    try: server.serve_forever()
    except KeyboardInterrupt: print("stopped")
    finally: server.server_close()
