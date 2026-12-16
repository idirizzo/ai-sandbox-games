"""Audit *.py files for hardcoded secrets, API keys, passwords, local IPs and Windows paths.
Writes: console report + requirements.txt + .env.example."""

import ast
import re
import sys
from pathlib import Path
from importlib.metadata import PackageNotFoundError, version as pkg_version

ROOT = Path(__file__).resolve().parent
SKIP_DIRS = {".venv", "venv", "__pycache__", ".git", ".idea", "node_modules"}

try:
    STDLIB = set(sys.stdlib_module_names)
except AttributeError:  # Python < 3.10
    STDLIB = {
        "argparse", "ast", "asyncio", "base64", "binascii", "bisect", "csv", "copy",
        "dataclasses", "datetime", "decimal", "enum", "functools", "getpass", "glob",
        "gzip", "hashlib", "html", "http", "importlib", "inspect", "io", "ipaddress",
        "itertools", "json", "locale", "logging", "math", "os", "pathlib", "platform",
        "queue", "random", "re", "shutil", "socket", "sqlite3", "statistics", "string",
        "subprocess", "sys", "tempfile", "textwrap", "threading", "time", "traceback",
        "typing", "unittest", "urllib", "uuid", "warnings", "webbrowser", "zipfile",
    }

RE_WIN_PATH = re.compile(r"\b[A-Za-z]:[\\/][^\s\"']*(?:[\\/][^\s\"']*)*")
RE_UNC_PATH = re.compile(r"\\\\[\w.\-]+(?:\\[\w.\-]+)+")
RE_IPV4 = re.compile(r"\b\d{1,3}(?:\.\d{1,3}){3}\b")
RE_SECRET_ASSIGN = re.compile(
    r"(?i)\b([A-Za-z_]*(?:TOKEN|APIKEY|API_KEY|SECRET|PASSWD|PASSWORD)[A-Za-z_]*)"
    r"\s*=\s*[\"']([^\"']+)[\"']"
)
RE_BROWSER_OPEN = re.compile(r"\bwebbrowser\s*\.\s*open\s*\(")

TOKEN_LIKE = [
    ("OPENAI_KEY", r"\bsk[-_](?:proj-)?[A-Za-z0-9_-]{16,}\b"),
    ("GITHUB_TOKEN", r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})\b"),
    ("SLACK_TOKEN", r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b"),
    ("GOOGLE_API_KEY", r"\bAIza[0-9A-Za-z_-]{35}\b"),
    ("JWT", r"\beyJ[A-Za-z0-9_-]{8}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\b"),
    ("HEX_SECRET", r"(?<!\w)[a-f0-9]{32,}(?!\w)"),
]

PKG_MAP = {
    "flask": "Flask", "requests": "requests", "dotenv": "python-dotenv",
    "bs4": "beautifulsoup4", "lxml": "lxml", "yaml": "PyYAML", "cv2": "opencv-python",
    "numpy": "numpy", "pandas": "pandas", "jwt": "PyJWT", "openai": "openai",
    "anthropic": "anthropic", "httpx": "httpx", "aiohttp": "aiohttp", "psutil": "psutil",
    "PIL": "Pillow", "pytesseract": "pytesseract", "dateutil": "python-dateutil",
    "rich": "rich", "click": "click", "typer": "typer", "pydantic": "pydantic",
    "websocket": "websocket-client", "serial": "pyserial", "scipy": "scipy",
    "matplotlib": "matplotlib", "pymysql": "PyMySQL", "psycopg2": "psycopg2-binary",
    "redis": "redis", "celery": "celery", "jinja2": "Jinja2", "werkzeug": "Werkzeug",
}


def py_files():
    out = []
    for p in sorted(ROOT.rglob("*.py")):
        rel = p.relative_to(ROOT)
        if any(part in SKIP_DIRS for part in rel.parts[:-1]):
            continue
        out.append(p)
    return out


def is_private(ip):
    parts = [int(x) for x in ip.split(".")]
    a, b = parts[0], parts[1]
    if any(x > 255 for x in parts):
        return False
    return a == 10 or (a == 192 and b == 168) or (a == 172 and 16 <= b <= 31) or a == 127


def mask(value):
    s = str(value)
    if len(s) <= 10:
        return s[:3] + "..."
    return s[:6] + "..." + " (%d chars)" % len(s)


def env_name(name):
    n = re.sub(r"[^A-Za-z0-9]+", "_", name.strip()).strip("_").upper() or "VAR"
    return "APP_" + n if len(n) <= 8 else n


def suggest_rel(p):
    parts = [x for x in re.split(r"[\\/]+", p) if x]
    last = parts[-1] if parts else "."
    tail = '"."' if last.endswith(":") or not last else '"%s"' % last
    return 'Path(__file__).resolve().parent / %s' % tail


def scan(path):
    findings = []
    seen = set()

    def add(kind, tag, line_no, value, text=None, note=""):
        key = (kind, tag, str(value))
        if key in seen:
            return
        seen.add(key)
        findings.append({
            "file": path.name, "line": line_no, "kind": kind, "tag": tag,
            "value": str(value), "text": text if text is not None else str(value),
            "note": note,
        })

    for no, raw in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        env_note = "already via os.getenv/os.environ" if ("os.getenv(" in line or "os.environ" in line) else ""

        for m in RE_WIN_PATH.finditer(raw):
            v = m.group(0)
            if len(v) > 3:
                add("path", "WIN_PATH", no, v, note=env_note)
        for m in RE_UNC_PATH.finditer(raw):
            add("path", "UNC_PATH", no, m.group(0), note=env_note)
        for m in RE_IPV4.finditer(raw):
            ip = m.group(0)
            if all(int(x) <= 255 for x in ip.split(".")):
                add("ip", "LOCAL_IP" if is_private(ip) else "IP", no, ip, note=env_note)
        for name, value in RE_SECRET_ASSIGN.findall(raw):
            v = value.strip()
            if len(v) < 3 or v.lower() in ("none", "null"):
                continue
            add("secret", env_name(name), no, v, text=mask(v), note=(env_note + " var: " + name).strip())
        for tag, pattern in TOKEN_LIKE:
            for m in re.finditer(pattern, raw):
                add("secret", tag, no, m.group(0), text=mask(m.group(0)), note=env_note)
        if RE_BROWSER_OPEN.search(raw):
            add("browser", "BROWSER_OPEN", no, line[:70], note=env_note)
    return findings


def collect_imports(path):
    try:
        tree = ast.parse(path.read_text(encoding="utf-8", errors="replace"))
    except SyntaxError:
        return set()
    mods = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                mods.add(a.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            mods.add(node.module.split(".")[0])
    return mods


def dump(rows, title):
    if not rows:
        return False
    print("\n== %s ==" % title)
    for r in rows:
        note = "   [%s]" % r["note"] if r["note"] else ""
        print("  [%s:%d] %-13s %s%s" % (r["file"], r["line"], r["tag"], r["text"], note))
    return True


def build_env_example(per_file):
    lines = [
        "# Generated by audit.py - Linux deploy.",
        "# Load in code with python-dotenv (load_dotenv()) or shell: set -a; . ./.env; set +a",
        "",
        "HEADLESS=0   # 1 -> skip webbrowser.open() on a headless server",
    ]
    vars_seen = {}
    paths = []

    for name in sorted(per_file):
        for f in per_file[name]:
            if f["kind"] == "secret":
                var = f["tag"]
                if var not in vars_seen:
                    vars_seen[var] = "%s:%d" % (f["file"], f["line"])
            elif f["kind"] == "ip":
                var = "APP_HOST"
                if var not in vars_seen:
                    vars_seen[var] = "%s:%d  (was %s)" % (f["file"], f["line"], f["value"])
            elif f["kind"] == "path":
                paths.append("# %s:%d  %s\n#   -> %s" % (f["file"], f["line"], f["value"], suggest_rel(f["value"])))

    for var, src in sorted(vars_seen.items()):
        default = "127.0.0.1" if var == "APP_HOST" else ""
        lines.append("%s=%s   # %s" % (var, default, src))

    if paths:
        lines += ["", "# --- Windows paths -> pathlib (relative) ---"] + paths

    return "\n".join(lines) + "\n"


def main():
    files = py_files()
    if not files:
        print("No .py files found in %s" % ROOT)
        return

    per_file = {}
    for path in files:
        per_file[path.name] = scan(path)

    pkgs = set()
    unknown = set()
    for path in files:
        for mod in collect_imports(path):
            if mod in STDLIB or mod in {p.stem for p in files}:
                continue
            canon = PKG_MAP.get(mod)
            if canon is None:
                unknown.add(mod)
            else:
                pkgs.add(canon)

    all_f = [f for rows in per_file.values() for f in rows]
    print("Audit %d .py file(s) in %s" % (len(files), ROOT))
    for path in files:
        print("  - %s" % path.name)
    print("findings: paths=%d ip=%d secrets=%d browser=%d" % (
        sum(1 for f in all_f if f["kind"] == "path"),
        sum(1 for f in all_f if f["kind"] == "ip"),
        sum(1 for f in all_f if f["kind"] == "secret"),
        sum(1 for f in all_f if f["kind"] == "browser"),
    ))

    dump([f for f in all_f if f["kind"] == "path"], "WINDOWS / UNC PATHS")
    dump([f for f in all_f if f["kind"] == "ip"], "LOCAL / PUBLIC IPs")
    dump([f for f in all_f if f["kind"] == "secret"], "SECRETS, API KEYS, PASSWORDS")
    dump([f for f in all_f if f["kind"] == "browser"], "webbrowser.open() CALLS")

    print("\n== REQUIREMENTS ==")
    for p in sorted(pkgs, key=str.lower):
        try:
            ver = pkg_version(p)
        except PackageNotFoundError:
            ver = None
        print("  %-20s %s" % (p, ver if ver else "(no version in current env)"))
    if unknown:
        print("  unmapped modules: %s" % ", ".join(sorted(unknown)))

    req_lines = ["# Generated by audit.py - only third-party imports actually used."]
    for p in sorted(pkgs, key=str.lower):
        try:
            ver = pkg_version(p)
        except PackageNotFoundError:
            ver = None
        req_lines.append("%s==%s" % (p, ver) if ver else p)
    if not pkgs:
        req_lines.append("# no third-party imports detected")
    (ROOT / "requirements.txt").write_text("\n".join(req_lines) + "\n", encoding="utf-8")

    (ROOT / ".env.example").write_text(build_env_example(per_file), encoding="utf-8")

    if any(f["kind"] == "browser" for f in all_f):
        print('\n== BROWSER GUARD (apply to every webbrowser.open call) ==\n')
        print('  import os, sys, webbrowser\n')
        print('  def open_browser(url):\n')
        print('      if os.getenv("HEADLESS", "0") != "1" and sys.platform == "win32":\n')
        print('          webbrowser.open(url)\n')

    print("\nWrote: requirements.txt, .env.example")


if __name__ == "__main__":
    main()
