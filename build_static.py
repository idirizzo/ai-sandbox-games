import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
PROJECTS = {
    "chess": ROOT / "generated_code" / "chess_8081" / "app.py",
    "cat-tank": ROOT / "generated_code" / "cat_tank_v3" / "app.py",
}

def extract_html(py_file: Path) -> str:
    src = py_file.read_text(encoding="utf-8")
    tree = ast.parse(src, filename=str(py_file))
    # 1. Ищем присваивание HTML / PAGE / INDEX / TEMPLATE
    for node in tree.body:
        if isinstance(node, (ast.Assign, ast.AnnAssign)) and getattr(node, "value", None):
            try:
                val = ast.literal_eval(node.value)
                if isinstance(val, str) and ("<!doctype html" in val.lower() or "<html" in val.lower()):
                    return val
            except Exception:
                pass
    # 2. Запасной поиск самой длинной строковой константы с HTML в файле
    candidates = [
        node.value for node in ast.walk(tree)
        if isinstance(node, ast.Constant) and isinstance(node.value, str)
        and ("<!doctype html" in node.value.lower() or "<html" in node.value.lower())
    ]
    if candidates:
        return max(candidates, key=len)
    raise RuntimeError(f"HTML content not found in {py_file}")

def main():
    DIST.mkdir(parents=True, exist_ok=True)
    for slug, src in PROJECTS.items():
        html = extract_html(src)
        out_dir = DIST / slug
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "index.html").write_text(html, encoding="utf-8")
        print(f"[OK] Built {out_dir / 'index.html'} ({len(html)} bytes)")

    index_html = """<!DOCTYPE html>
<html lang="ru">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>AI Sandbox Games</title>
<style>body{margin:0;min-height:100vh;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:16px;background:#141621;color:#e8e8f0;font-family:system-ui,sans-serif}a{padding:12px 24px;border-radius:8px;background:#232842;color:#f2c14e;text-decoration:none;font-size:18px;border:1px solid #3a3f5c}a:hover{background:#2f3659}</style>
</head><body><h1>AI Sandbox</h1><a href="./chess/">Chess 8081</a><a href="./cat-tank/">Cat Tank v3</a></body></html>"""
    (DIST / "index.html").write_text(index_html, encoding="utf-8")
    print("[OK] Built dist/index.html")

if __name__ == "__main__":
    main()