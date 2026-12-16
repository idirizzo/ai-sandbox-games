class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path in ("/", "/index.html"):
            body = HTML.encode("utf-8")
            ctype = "text/html; charset=utf-8"
        else:
            body = b"Not Found"
            ctype = "text/plain; charset=utf-8"
        self.send_response(200 if ctype.startswith("text/html") else 404)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        pass


def main():
    server = http.server.HTTPServer(("0.0.0.0", 8080), Handler)
    threading.Timer(0.4, lambda: webbrowser.open("http://127.0.0.1:8080")).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
