import base64, re, shutil, subprocess, sys, tarfile
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

SERVER_IP = "92.5.121.90"
SERVER_USER = "ubuntu"
SSH_KEY = r"d:\oracle key\ssh-key-2026-12-14.key"
SSH_OPTS = ["-o", "BatchMode=yes", "-o", "ConnectTimeout=15"]

DEPLOY_ROOT = Path(r"D:\Projects\ai-sandbox-deploy")
HALDI_GEN_DIR = Path(r"D:\Projects\ai-sandbox\generated_code")
LOCAL_GEN_DIR = DEPLOY_ROOT / "generated_code"
STAGING_DIR = DEPLOY_ROOT / "staging"

PROJECTS = {
    "chess": HALDI_GEN_DIR / "chess_8081",
    "cats": HALDI_GEN_DIR / "cat_tank_v3",
}

WRAPPER_CODE = """import runpy, socketserver, webbrowser
webbrowser.open = lambda *a, **k: False
_orig_bind = socketserver.TCPServer.server_bind
def _patched_bind(self):
    self.server_address = ("0.0.0.0", 8000)
    return _orig_bind(self)
socketserver.TCPServer.server_bind = _patched_bind
runpy.run_path("app.py", run_name="__main__")
"""

DOCKERFILE_CODE = """FROM python:3.12-slim
WORKDIR /app
COPY . .
EXPOSE 8000
CMD ["python", "-u", "wrapper.py"]
"""

def compose_yaml(slug):
    return (
        "services:\n  app:\n    build: .\n"
        f"    container_name: {slug}\n"
        "    restart: unless-stopped\n    mem_limit: 256m\n"
        "    networks:\n      - webnet\n\n"
        "networks:\n  webnet:\n    external: true\n"
    )

def run_cmd(cmd):
    print("> " + " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True)

def make_slug(raw):
    return re.sub(r"[^a-z0-9-]+", "-", raw.strip().lower()).strip("-")

def resolve_project(name):
    raw = name.strip()
    key = raw.lower()
    if key in PROJECTS:
        return key, PROJECTS[key]
    for base in (HALDI_GEN_DIR, LOCAL_GEN_DIR):
        cand = base / raw
        if cand.is_dir() and (cand / "app.py").exists():
            slug = make_slug(raw)
            if slug:
                return slug, cand
    return None, None

def prepare_bundle(slug, src_dir):
    if not (src_dir / "app.py").exists():
        raise FileNotFoundError(f"app.py not found in {src_dir}")
    target_dir = STAGING_DIR / slug
    if target_dir.exists():
        shutil.rmtree(target_dir)
    target_dir.mkdir(parents=True, exist_ok=True)
    skip = {"__pycache__", ".venv", ".git", "_backups"}
    for item in src_dir.iterdir():
        if item.name in skip:
            continue
        dest = target_dir / item.name
        if item.is_dir():
            shutil.copytree(item, dest)
        else:
            shutil.copy2(item, dest)
    (target_dir / "wrapper.py").write_text(WRAPPER_CODE, encoding="utf-8", newline="\n")
    (target_dir / "Dockerfile").write_text(DOCKERFILE_CODE, encoding="utf-8", newline="\n")
    (target_dir / "docker-compose.yml").write_text(compose_yaml(slug), encoding="utf-8", newline="\n")
    archive_path = STAGING_DIR / f"{slug}.tar.gz"
    with tarfile.open(archive_path, "w:gz") as tar:
        for item in target_dir.iterdir():
            tar.add(item, arcname=item.name)
    return archive_path

def build_remote_script(slug, remote_tmp, ip):
    py_code = (
        "from pathlib import Path\n"
        "apps_dir = Path.home() / 'apps'\n"
        "proxy_file = Path.home() / 'proxy' / 'Caddyfile'\n"
        f"ip = '{ip}'\n"
        "apps = sorted([p.name for p in apps_dir.iterdir() if p.is_dir() and (p / 'docker-compose.yml').exists()])\n"
        "links = ''.join([f'<li><a href=\"http://{n}.{ip}.nip.io\">{n}</a></li>' for n in apps])\n"
        "lines = [\n"
        "    ':80 {',\n"
        "    '    header Content-Type \"text/html; charset=utf-8\"',\n"
        "    '    respond <<HTML',\n"
        "    '    <!doctype html><html><head><meta charset=\"utf-8\"><title>AI Sandbox</title></head>',\n"
        "    f'    <body style=\"font-family:sans-serif;max-width:600px;margin:40px auto\"><h2>Apps ({ip})</h2><ul>{links}</ul></body></html>',\n"
        "    '    HTML 200',\n"
        "    '}',\n"
        "    '',\n"
        "]\n"
        "for n in apps:\n"
        "    lines.append(f'http://{n}.{ip}.nip.io {{')\n"
        "    lines.append(f'    reverse_proxy {n}:8000')\n"
        "    lines.append('}')\n"
        "    lines.append('')\n"
        "proxy_file.write_text('\\n'.join(lines), encoding='utf-8')\n"
        "print('CADDY_APPS=' + ','.join(apps))\n"
    )
    chk_code = (
        "import time, urllib.request\n"
        f"host = '{slug}.{ip}.nip.io'\n"
        "ok = False\n"
        "last = 'no response'\n"
        "for i in range(8):\n"
        "    time.sleep(1)\n"
        "    try:\n"
        "        req = urllib.request.Request('http://127.0.0.1/', headers={'Host': host})\n"
        "        with urllib.request.urlopen(req, timeout=3) as r:\n"
        "            print(f'HTTP_CHECK={r.status}')\n"
        "            ok = (200 <= r.status < 400)\n"
        "            if ok: break\n"
        "            last = r.status\n"
        "    except Exception as e:\n"
        "        last = e\n"
        "if not ok:\n"
        "    print(f'HTTP_CHECK=FAIL {last}')\n"
        "    raise SystemExit(2)\n"
    )
    py_b64 = base64.b64encode(py_code.encode("utf-8")).decode("ascii")
    chk_b64 = base64.b64encode(chk_code.encode("utf-8")).decode("ascii")
    return (
        "set -e\n"
        f"mkdir -p ~/apps/{slug}\n"
        f"rm -rf ~/apps/{slug}/*\n"
        f"tar -xzf {remote_tmp} -C ~/apps/{slug}\n"
        f"rm -f {remote_tmp}\n"
        f"cd ~/apps/{slug}\n"
        "docker compose up -d --build\n"
        f"echo {py_b64} | base64 -d | python3 -\n"
        "docker exec caddy-proxy caddy reload --config /etc/caddy/Caddyfile\n"
        f"if ! echo {chk_b64} | base64 -d | python3 -; then\n"
        f"    docker logs --tail 25 {slug} || true\n"
        "    exit 2\n"
        "fi\n"
    )

def deploy_project(slug, src_dir):
    print(f"\n=== Деплой '{slug}' из {src_dir} ===", flush=True)
    archive = prepare_bundle(slug, src_dir)
    remote_host = f"{SERVER_USER}@{SERVER_IP}"
    remote_tmp = f"/tmp/{slug}.tar.gz"
    run_cmd(["scp", *SSH_OPTS, "-i", SSH_KEY, str(archive), f"{remote_host}:{remote_tmp}"])
    b64 = base64.b64encode(build_remote_script(slug, remote_tmp, SERVER_IP).encode("utf-8")).decode("ascii")
    run_cmd(["ssh", *SSH_OPTS, "-i", SSH_KEY, remote_host, f"echo {b64} | base64 -d | bash"])
    url = f"http://{slug}.{SERVER_IP}.nip.io"
    print(f"\nORACLE_URL={url}")
    print(f"ORACLE_INDEX=http://{SERVER_IP}")
    print(f"[OK] Готово: {url}")

def main():
    if len(sys.argv) < 2:
        print("Использование: deploy.bat <project|all|slug path>")
        sys.exit(1)
    target = sys.argv[1].strip()
    if target.lower() == "all":
        for slug, path in PROJECTS.items():
            deploy_project(slug, path)
    elif len(sys.argv) >= 3:
        deploy_project(make_slug(target), Path(sys.argv[2]))
    else:
        slug, path = resolve_project(target)
        if not path:
            print(f"Неизвестный проект '{target}' (не найден в {HALDI_GEN_DIR} и {LOCAL_GEN_DIR})")
            sys.exit(1)
        deploy_project(slug, path)

if __name__ == "__main__":
    main()
