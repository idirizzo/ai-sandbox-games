def do_POST(self):
        path = self.path.split('?')[0]
        n = int(self.headers.get('Content-Length') or 0)
        data = json.loads(self.rfile.read(n) or b'{}') if n else {}
        if path == '/move':
            r = do_move(int(data['from']), int(data['to']))
        elif path == '/undo':
            r = do_undo()
        elif path == '/reset':
            r = do_reset()
        else:
            r = None
        self.send(json.dumps(r if isinstance(r, dict) else state_json(), ensure_ascii=False), 'application/json')
