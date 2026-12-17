argv = sys.argv[1:]
print_roots = "--print-roots" in argv
host = env LOGSTATS_HOST or DEFAULT_HOST; port...
parse --host/--port from args
idx = build_index()
if print_roots: print_roots_info(idx); return 0 (after printing files count)
server = Server((host,port), idx); serve_forever with KeyboardInterrupt handling
