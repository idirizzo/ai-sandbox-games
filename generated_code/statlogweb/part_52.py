try: server = ThreadingHTTPServer(...)
except OSError as exc: sys.exit(f"[!] cannot bind {HOST}:{PORT}: {exc}")
