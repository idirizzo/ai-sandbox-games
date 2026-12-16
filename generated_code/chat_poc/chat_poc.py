# -*- coding: utf-8 -*-
"""Chat POC v2 - локальный просмотр логов чата (chat_logs) на http://127.0.0.1:8000.
Тело сообщения жирное, служебные строки (телефон, ID, дата, статус) - мелкие."""
import json
from pathlib import Path
from urllib.parse import parse_qs, unquote
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

ROOT = Path(r"D:\Projects\ai-sandbox")
LOG_DIR = ROOT / "chat_logs"
EXTS = {".log", ".txt", ".md", ".json"}
HOST, PORT = "127.0.0.1", 8000
MAX_CHARS = 200_000

PAGE = """<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<title>Chat POC</title>
<style>
*{box-sizing:border-box}
body{margin:0;min-height:100vh;color:#eaf2ff;font-family:"Segoe UI",system-ui,sans-serif;
background:linear-gradient(135deg,#0f172a 0%,#1b2a4a 45%,#2b1d4f 100%)}
header{display:flex;align-items:center;justify-content:space-between;padding:22px 30px}
h1{margin:0;font-size:22px}.sub{color:#9fb3d6;font-size:13px;margin-top:5px}
button{border:0;cursor:pointer;padding:11px 20px;border-radius:12px;font-weight:600;color:#fff;
background:linear-gradient(135deg,#3b82f6,#8b5cf6);box-shadow:0 8px 24px rgba(99,102,241,.35)}
button:hover{transform:translateY(-1px)}
.wrap{max-width:1150px;margin:0 auto;padding:0 30px 46px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:16px}
.card{padding:16px;border-radius:16px;cursor:pointer;background:rgba(255,255,255,.06);
border:1px solid rgba(255,255,255,.12);transition:.18s}
.card:hover{transform:translateY(-2px);border-color:#60a5fa}
.card.active{border-color:#34d399;box-shadow:inset 0 0 0 1px #34d399}
.name{font-weight:600;font-size:15px;word-break:break-all}.meta{color:#9fb3d6;font-size:12px;margin-top:8px}
#log{margin:22px 0 0;padding:20px;border-radius:16px;background:rgba(4,10,24,.75);
border:1px solid rgba(255,255,255,.1);max-height:62vh;overflow:auto;line-height:1.5}
.line-body{white-space:pre-wrap;font-size:13.5px;font-weight:650;color:#eaf2ff;padding:1px 0}
.line-meta{white-space:pre-wrap;font-size:11.5px;font-weight:400;color:#8fa3c4;
padding:1px 0 3px;border-left:2px solid rgba(96,165,250,.35);padding-left:10px}
.kv{font-family:Consolas,"Courier New",monospace;font-size:10.5px;color:#a7b8d4;
background:rgba(255,255,255,.07);border-radius:6px;padding:1px 5px}
.empty{color:#9fb3d6;padding:18px 0}
</style>
</head>
<body>
<header><div><h1>Chat POC &middot; логи чата</h1><div class="sub">chat_logs &middot; http://127.0.0.1:8000</div></div>
<button id="btn">Обновить</button></header>
<div class="wrap"><div class="grid" id="files"></div><div id="log">Выберите файл в списке выше.</div></div>
<script>
const $=id=>document.getElementById(id);let current=null;
const esc=s=>String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;");
const kb=n=>(n/1024).toFixed(1)+" KB";
function isMeta(line){
 const t=line.trim();
 if(!t||t.length>60)return false;
 if(/^[-•│+]/.test(t))return true;
 if(/^(?:\\+?7|8)[\\s()-]*\\d[\\s()-]*\\d{2,}(?:[\\s-]*\\d{2}){2}$/.test(t))return true;
 return /(?:user_id|chat_id|\\bid\\b|телефон|phone|tel|@username|дата|время|статус)/i.test(t);
}
function markKv(html){
 return html.replace(/\\+?7[\\s()-]*\\d{3}[\\s()-]*\\d{2}[\\s()-]*\\d{2}/g,m=>`<span class="kv">${m}</span>`)
 .replace(/(?:user_id|chat_id|\\bid\\b)\\s*[:=#]\\s*[^\\s<]+/gi,m=>`<span class="kv">${m}</span>`);
}
function renderLog(text){
 const lines=String(text||"").split(/\\r?\\n/);
 $("log").innerHTML=lines.map(l=>{
  const cls=isMeta(l)?"line-meta":"line-body";
  return `<div class="${cls}">${markKv(esc(l))||"&nbsp;"}</div>`;
 }).join("");
}
async function loadFiles(){
 const list=await (await fetch("/api/files")).json();
 $("files").innerHTML=list.length?list.map(f=>`<div class="card${f.name===current?" active":""}" data-n="${encodeURIComponent(f.name)}">
 <div class="name">${esc(f.name)}</div><div class="meta">${kb(f.size)} &middot; ${new Date(f.mtime*1000).toLocaleString()}</div></div>`).join(""):"<div class='empty'>В папке chat_logs пока нет логов.</div>";
}
async function openLog(name){current=name;$("log").textContent="";renderLog((await (await fetch("/api/log?name="+encodeURIComponent(name))).json()).text);loadFiles();}
document.addEventListener("click",e=>{const c=e.target.closest(".card");if(c)openLog(decodeURIComponent(c.dataset.n));});
$("btn").onclick=()=>{loadFiles().then(()=>current&&openLog(current));};
loadFiles();
</script>
</body>
</html>"""


def log_files():
    if not LOG_DIR.is_dir():
        return []
    items = [p for p in LOG_DIR.iterdir() if p.is_file() and p.suffix.lower() in EXTS]
    items.sort(key=lambda p: (p.stat().st_mtime, p.name), reverse=True)
    out = []
    for p in items:
        st = p.stat()
        out.append({"name": p.name, "size": st.st_size, "mtime": int(st.st_mtime)})
    return out


def read_log(name):
    base = LOG_DIR.resolve()
    target = (base / Path(name or "")).resolve()
    ok = target.is_file() and target.suffix.lower() in EXTS and str(target).startswith(str(base))
    if not ok:
        return {"name": name, "text": "", "truncated": False}
    size = target.stat().st_size
    raw = target.read_bytes()[-MAX_CHARS:]
    return {
        "name": Path(name).name,
        "text": raw.decode("utf-8", errors="replace"),
        "truncated": size > MAX_CHARS,
    }


class Handler(BaseHTTPRequestHandler):
    def _send(self, body, ctype="text/html; charset=utf-8"):
        raw = body.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        path, _, query = unquote(self.path).partition("?")
        qs = parse_qs(query)
        if path == "/":
            return self._send(PAGE)
        if path == "/api/files":
            body = json.dumps(log_files(), ensure_ascii=False)
            return self._send(body, "application/json; charset=utf-8")
        if path == "/api/log":
            name = (qs.get("name") or [""])[0]
            body = json.dumps(read_log(name), ensure_ascii=False)
            return self._send(body, "application/json; charset=utf-8")
        self._send("<h1>404</h1>")

    def log_message(self, fmt, *args):
        pass


def main():
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    print(f"[INFO] logs dir : {LOG_DIR}")
    print(f"[INFO] url      : http://{HOST}:{PORT}")
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[INFO] stopped by user")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
