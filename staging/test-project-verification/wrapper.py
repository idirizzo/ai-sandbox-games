import runpy, socketserver, webbrowser
webbrowser.open = lambda *a, **k: False
_orig_bind = socketserver.TCPServer.server_bind
def _patched_bind(self):
    self.server_address = ("0.0.0.0", 8000)
    return _orig_bind(self)
socketserver.TCPServer.server_bind = _patched_bind
runpy.run_path("app.py", run_name="__main__")
