def parse_plain(line):
    m = TS_RE.match(line.strip())  # leading timestamp optional
