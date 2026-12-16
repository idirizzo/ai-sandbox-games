if __name__ == "__main__":
    server = ThreadingHTTPServer(("0.0.0.0", 8081), Handler)
    print("http://127.0.0.1:8081")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()
