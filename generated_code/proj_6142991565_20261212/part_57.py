class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, fmt, *args): pass

    def send(self, body, ctype='text/html'):
        b = body.encode('utf-8')
        self.send_response(200)
        self.send_header('Content-Type', ctype + '; charset=utf-8')
        self.send_header('Content-Length', str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        path = self.path.split('?')[0]
        if path == '/':
            self.send(HTML.replace('__STATE__', json.dumps(state_json(), ensure_ascii=False)))
        elif path == '/state':
            self.send(json.dumps(state_json(), ensure_ascii=False), 'application/json')
        else:
            self.send('404', 'text/plain')  # hmm send_response 200 always... fine, minor
