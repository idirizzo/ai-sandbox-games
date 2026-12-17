import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
GEN = ROOT / "generated_code"

ALIASES = {
    "chess_8081": ("chess", "Chess 8081"),
    "cat_tank_v3": ("cat-tank", "Cat Tank v3"),
}

def make_slug(name: str) -> str:
    return re.sub(r"[^a-z0-9-]+", "-", name.strip().lower()).strip("-")

def extract_html(py_file: Path) -> str | None:
    try:
        src = py_file.read_text(encoding="utf-8", errors="ignore")
        tree = ast.parse(src, filename=str(py_file))
    except Exception:
        return None
    for node in tree.body:
        if isinstance(node, (ast.Assign, ast.AnnAssign)) and getattr(node, "value", None):
            try:
                val = ast.literal_eval(node.value)
                if isinstance(val, str) and ("<!doctype html" in val.lower() or "<html" in val.lower()):
                    return val
            except Exception:
                pass
    candidates = [
        node.value for node in ast.walk(tree)
        if isinstance(node, ast.Constant) and isinstance(node.value, str)
        and ("<!doctype html" in node.value.lower() or "<html" in node.value.lower())
    ]
    return max(candidates, key=len) if candidates else None

def discover_projects():
    items = []
    if not GEN.is_dir():
        return items
    for d in sorted(GEN.iterdir()):
        if not d.is_dir() or d.name.startswith(".") or d.name.startswith("_"):
            continue
        app = d / "app.py"
        if not app.is_file():
            continue
        slug, title = ALIASES.get(d.name, (make_slug(d.name), d.name))
        if slug:
            items.append((slug, title, app))
    return items

def main():
    DIST.mkdir(parents=True, exist_ok=True)
    built = []
    for slug, title, src in discover_projects():
        html = extract_html(src)
        if not html:
            print(f"[SKIP] No inline HTML in {src}")
            continue
        out_dir = DIST / slug
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "index.html").write_text(html, encoding="utf-8")
        built.append((slug, title))
        print(f"[OK] Built {out_dir / 'index.html'} ({len(html)} bytes)")

    links = "\n".join(f'<a href="./{slug}/">{title}</a>' for slug, title in built)
    index_html = f"""<!DOCTYPE html>
<html lang="ru">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>AI Sandbox Games</title>
<style>body{{margin:0;min-height:100vh;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;background:#141621;color:#e8e8f0;font-family:system-ui,sans-serif;padding:24px}}h1{{margin-bottom:8px}}a{{min-width:240px;text-align:center;padding:12px 24px;border-radius:8px;background:#232842;color:#f2c14e;text-decoration:none;font-size:18px;border:1px solid #3a3f5c}}a:hover{{background:#2f3659}}</style>
</head><body><h1>AI Sandbox</h1>
{links}
</body></html>"""
    (DIST / "index.html").write_text(index_html, encoding="utf-8")
    print(f"[OK] Built dist/index.html ({len(built)} projects)")

if __name__ == "__main__":
    main()
