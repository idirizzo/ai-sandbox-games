TS_SPEAKER_RE = re.compile(r"^\s*\[(?P<ts>[^\]]{1,64})\]\s+(?P<user>[A-Za-z0-9_.\- ]{1,64}?)\s*:\s*(?P<text>.*)$")
