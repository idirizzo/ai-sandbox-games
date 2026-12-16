class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass  # quiet? keep default maybe. Use silence for cleanliness.

    def do_GET(self):
        if self.path == '/' or self.path.startswith('/?'):
            body = HTML.replace('__STATE__', json.dumps(state_json()))
            send html utf-8
        elif self.path == '/state':
            send json state_json()
        else: 404

    def do_POST(self):
        if self.path == '/move':
            n = int(self.headers['Content-Length'])
            data = json.loads(self.rfile.read(n))
            with LOCK: apply move
            return state json
