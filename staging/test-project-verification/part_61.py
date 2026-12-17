threading.Timer(0.4, lambda: webbrowser.open("http://127.0.0.1:%d" % PORT)).start()
    server.serve_forever()
