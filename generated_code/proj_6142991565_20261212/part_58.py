def do_POST(self):
        path = self.path.split('?')[0]
        n = int(self.headers.get('Content-Length') or 0)
        data = json.loads(self.rfile.read(n) or b'{}') if n else {}
        out = None
        with LOCK:
            if path == '/move':
                out = do_move(int(data['from']), int(data['to']))   # careful nested lock!
