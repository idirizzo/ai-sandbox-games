def main():
    do_reset()
    server = http.server.ThreadingHTTPServer(("0.0.0.0", PORT), Handler)  # or HTTPServer per rules
