TS_RE = re.compile(r"(?P<ts>\d{4}-\d{2}-\d{2}[ T]\d{1,2}:\d{2}(?::\d{2})?)")
ROLE_PREFIX_RE = re.compile(r"^\s*(?:\[|\()?\s*(?P<role>[A-Za-z0-9_\-./ ]{1,24})\s*(?:\]|\))?\s*[:\-–—]\s*", ...)
