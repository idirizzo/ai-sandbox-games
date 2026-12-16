import http.server, threading, webbrowser

HTML = r"""..."""

class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        body = HTML.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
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
        server.shutdown()

if __name__ == "__main__":
    main()
