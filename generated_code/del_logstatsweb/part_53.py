def _send(self, status=200, body=b"", ctype="text/html; charset=utf-8", extra_headers=None):
    self.send_response(status)
    self.send_header("Content-Type", ctype)
    self.send_header("Content-Length", str(len(body)))
    if extra_headers: for k,v in ...: send_header
    self.end_headers()
    if body: self.wfile.write(body)
