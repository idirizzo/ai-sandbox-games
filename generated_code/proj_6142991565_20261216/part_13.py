if __name__ == "__main__":
    server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    print("http://127.0.0.1:%d" % PORT)
    if os.getenv("HEADLESS") != "1":
        threading.open = True
        webbrowser.open("http://127.0.0.1:%d" % PORT)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()
