import base64
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile

SERVER_IP = "92.5.121.90"
SERVER_USER = "ubuntu"
SSH_KEY = r"d:\oracle key\ssh-key-2026-12-14.key"

DEPLOY_ROOT = Path(r"D:\Projects\ai-sandbox-deploy")
STAGING_DIR = DEPLOY_ROOT / "staging"

PROJECTS = {
    "chess": Path(r"D:\Projects\ai-sandbox\generated_code\chess_8081"),
    "cats": Path(r"D:\Projects\ai-sandbox\generated_code\cat_tank_v3"),
}

WRAPPER_CODE = """import runpy
import socketserver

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

def compose_yaml(slug: str) -> str:
    return (
        "services:\n"
        "  app:\n"
        "    build: .\n"
        f"    container_name: {slug}\n"
        "    restart: unless-stopped\n"
        "    mem_limit: 256m\n"
        "    networks:\n"
        "      - webnet\n\n"
        "networks:\n"
        "  webnet:\n"
        "    external: true\n"
    )

def run_cmd(cmd: list[str]) -> None:
    print("> " + " ".join(cmd))
    subprocess.run(cmd, check=True)

def prepare_bundle(slug: str, src_dir: Path) -> Path:
    app_file = src_dir / "app.py"
    if not app_file.exists():
        raise FileNotFoundError(f"Не найден app.py в {src_dir}")
    target_dir = STAGING_DIR / slug
    if target_dir.exists():
        shutil.rmtree(target_dir)
    target_dir.mkdir(parents=True, exist_ok=True)
    for item in src_dir.iterdir():
        if item.name in {"__pycache__", ".venv", ".git"}:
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

def build_remote_script(slug: str, remote_tmp: str, ip: str) -> str:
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
        "    lines.append(f'http://{n}.{ip}.nip.io {')\n"
        "    lines.append(f'    reverse_proxy {n}:8000')\n"
        "    lines.append('}')\n"
        "    lines.append('')\n"
        "proxy_file.write_text('\\n'.join(lines), encoding='utf-8')\n"
    )
    py_b64 = base64.b64encode(py_code.encode("utf-8")).decode("ascii")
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
    )

def deploy_project(slug: str, src_dir: Path) -> None:
    print(f"\n=== Деплой '{slug}' из {src_dir} ===")
    archive = prepare_bundle(slug, src_dir)
    remote_host = f"{SERVER_USER}@{SERVER_IP}"
    remote_tmp = f"/tmp/{slug}.tar.gz"
    run_cmd(["scp", "-i", SSH_KEY, str(archive), f"{remote_host}:{remote_tmp}"])
    b64 = base64.b64encode(build_remote_script(slug, remote_tmp, SERVER_IP).encode("utf-8")).decode("ascii")
    run_cmd(["ssh", "-i", SSH_KEY, remote_host, f"echo {b64} | base64 -d | bash"])
    print(f"\n[OK] Готово: http://{slug}.{SERVER_IP}.nip.io")

def main() -> None:
    if len(sys.argv) < 2:
        print("Использование: deploy.bat <chess | cats | all | slug path>")
        sys.exit(1)
    target = sys.argv[1].lower()
    if target == "all":
        for slug, path in PROJECTS.items():
            deploy_project(slug, path)
    elif len(sys.argv) >= 3:
        deploy_project(target, Path(sys.argv[2]))
    elif target in PROJECTS:
        deploy_project(target, PROJECTS[target])
    else:
        print(f"Неизвестный проект '{target}'")
        sys.exit(1)

if __name__ == "__main__":
    main()
