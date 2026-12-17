def do_GET(self):
    try:
        parsed = urlparse(self.path)
        path = parsed.path.rstrip("/") or "/"
        qs = parse_qs(parsed.query)
        if path == "/": body = render_dashboard(...)
        elif path == "/diag": ...
        elif path == "/file": ...
        elif path == "/dialog": ...
        elif path == "/api/stats": json
        elif path == "/reindex": rebuild + redirect 302 to "/"
        else: 404
    except Exception as exc:
        body = error_page(500, traceback.format_exc())
