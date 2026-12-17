def main():
    server = http.server.HTTPServer(("0.0.0.0", 8080), Handler)
    threading.Timer(0.4, lambda: webbrowser.open("http://127.0.0.1:8080")).start()
    try: server.serve_forever()
    except KeyboardInterrupt: server.shutdown()
