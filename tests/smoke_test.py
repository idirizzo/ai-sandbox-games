import os
import re
import socket
import subprocess
import sys
import time
import unittest
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]

class SmokeTest(unittest.TestCase):
    def test_01_static_build(self):
        res = subprocess.run([sys.executable, str(ROOT / "build_static.py")], capture_output=True, text=True)
        self.assertEqual(res.returncode, 0, res.stderr)
        for rel in ("dist/index.html", "dist/chess/index.html", "dist/cat-tank/index.html"):
            p = ROOT / rel
            self.assertTrue(p.is_file(), f"Missing {rel}")
            txt = p.read_text(encoding="utf-8")
            self.assertIn("<html", txt.lower())

    def test_02_apps_http(self):
        for rel_app in ("generated_code/chess_8081/app.py", "generated_code/cat_tank_v3/app.py"):
            src_path = ROOT / rel_app
            orig = src_path.read_text(encoding="utf-8")
            port = free_port()
            # Подменяем порт на свободный и отключаем открытие браузера во временном запуске
            patched = re.sub(r"\bPORT\s*=\s*\d+", f"PORT = {port}", orig)
            patched = re.sub(r"\(\s*['\"](?:0\.0\.0\.0|127\.0\.0\.1)['\"]\s*,\s*\d+\s*\)", f'("127.0.0.1", {port})', patched)
            patched = re.sub(r"webbrowser\.open\([^)]*\)", "None", patched)
            tmp_app = src_path.parent / "_test_tmp_app.py"
            tmp_app.write_text(patched, encoding="utf-8")
            proc = None
            try:
                env = dict(os.environ, HEADLESS="1", PORT=str(port))
                proc = subprocess.Popen([sys.executable, str(tmp_app)], cwd=str(src_path.parent), env=env)
                ok = False
                for _ in range(25):
                    try:
                        with urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=1) as r:
                            body = r.read().decode("utf-8", errors="ignore")
                            self.assertEqual(r.status, 200)
                            self.assertIn("<html", body.lower())
                            ok = True
                            break
                    except Exception:
                        time.sleep(0.2)
                self.assertTrue(ok, f"Server {rel_app} did not respond on port {port}")
            finally:
                if proc and proc.poll() is None:
                    proc.terminate()
                    proc.wait(timeout=5)
                if tmp_app.exists():
                    tmp_app.unlink()

if __name__ == "__main__":
    unittest.main(verbosity=2)