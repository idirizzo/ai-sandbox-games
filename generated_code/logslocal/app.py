# LocalLogs — логи всех, кто писал Халди: список пользователей + диалог (Халди слева, пользователь справа)
import os, re, json, webbrowser, threading
from datetime import datetime
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

ROOT = r"D:\Projects\ai-sandbox"
PORT = int(os.getenv("PORT", "8080"))
EXTS = (".log", ".jsonl", ".ndjson", ".txt")
SKIP_DIRS = {".venv", "__pycache__", ".git", "node_modules", ".idea"}
MAX_SIZE = 25 * 1024 * 1024
MAX_FILES = 3000

TS_RE = re.compile(r"(\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}(?::\d{2})?)")
LEAD_BRACKET = re.compile(r"^\[([^\]]{1,32})\]\s*[:\-]?\s*(.*)$")
LEAD_BOLD = re.compile(r"^\*\*([^*]{1,40})\*\*:?\s*(.*)$")
PLAIN_NAME = re.compile(r"^([A-Za-z0-9_ .\-]{1,32}):\s+(.*)$")
NAME_OK = re.compile(r"^[A-Za-z][A-Za-z0-9_ .\-]{0,31}$")
HALDI_WORDS = ("haldi", "assistant", "bot", "system", "ai")

USERS = {}


def is_haldi(name):
    n = (name or "").strip().lower()
    return any(w in n for w in HALDI_WORDS)


def clean(s):
    s = (s or "").strip()
    while s and (s[0] in "*[]()" or s[-1] in "*[]()"):
        if s[0] in "*[]()" :
            s = s.strip("*").strip("[]() ").strip()
        else:
            s = s[::-1].strip("*[]() ")[::-1].strip()
    return s.strip().strip("*").strip("[]() ").strip()


def parse_json(line, fallback=""):
    try:
        rec = json.loads(line)
    except Exception:
        return None
    if not isinstance(rec, dict):
        return None
    role_raw = str(rec.get("role") or "").lower()
    name = clean(str(rec.get("name") or rec.get("user") or rec.get("author") or rec.get("who") or ""))
    text = str(rec.get("content") or rec.get("text") or rec.get("message") or "")
    ts = str(rec.get("ts") or rec.get("timestamp") or rec.get("date") or rec.get("time") or "").replace(" ", "T")
    if not name and not role_raw:
        return None
    author = name or fallback
    role = "haldi" if (role_raw in ("assistant", "bot", "system") or is_haldi(author)) else "user"
    return {"ts": ts, "author": author, "role": role, "text": text[:400]}


def parse_line(line, fallback=""):
    s = line.strip()
    if len(s) < 2:
        return None
    ts, body = "", s
    m = TS_RE.search(s[:80])
    if m:
        ts = m.group(1).replace(" ", "T")
        body = s[m.end():].lstrip(" ]:-\t").strip()
    name = ""
    for rx in (LEAD_BRACKET, LEAD_BOLD):
        mm = rx.match(body)
        if not mm:
            continue
        cand = clean(mm.group(1))
        rest = mm.group(2).strip()
        if is_haldi(cand) or not rest:
            name, body = cand, rest
            break
    if not name:
        mm = PLAIN_NAME.match(body)
        if mm and NAME_OK.match(mm.group(1)):
            name, body = clean(mm.group(1)), mm.group(2).strip()
    author = name or fallback
    role = "haldi" if is_haldi(author) else "user"
    return {"ts": ts, "author": author, "role": role, "text": body[:400]}


def add(rec, file_ts, fname):
    key = (rec["author"] or "(без имени)").lower()
    u = USERS.setdefault(key, {"name": rec["author"] or "(без имени)", "count": 0, "haldi_count": 0,
                               "first": "", "last": "", "files": set(), "msgs": []})
    t = rec["ts"] or file_ts
    if not u["first"] or t < u["first"]:
        u["first"] = t
    if t > u["last"]:
        u["last"] = t
    if rec["role"] == "user":
        u["count"] += 1
    else:
        u["haldi_count"] += 1
    u["files"].add(fname)
    u["msgs"].append({"ts": t, "role": rec["role"], "text": rec["text"]})


def scan():
    used = 0
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d.lower() not in SKIP_DIRS]
        for fn in sorted(filenames):
            ext = os.path.splitext(fn)[1].lower()
            if ext not in EXTS or used >= MAX_FILES:
                continue
            path = os.path.join(dirpath, fn)
            try:
                if os.path.getsize(path) > MAX_SIZE:
                    continue
                used += 1
                stem = os.path.splitext(fn)[0]
                fallback = stem if (ext in (".log", ".jsonl") and NAME_OK.match(stem)) else ""
                file_ts = datetime.fromtimestamp(os.path.getmtime(path)).strftime("%Y-%m-%dT%H:%M")
                with open(path, "r", encoding="utf-8", errors="replace") as fh:
                    for line in fh:
                        if not line.strip():
                            continue
                        rec = parse_json(line, fallback) if line.lstrip()[:1] == "{" else None
                        if rec is None:
                            rec = parse_line(line, fallback)
                        if rec is None or not rec["text"]:
                            continue
                        add(rec, file_ts, fn)
            except OSError:
                continue


def users_payload():
    out = []
    for u in USERS.values():
        preview = ""
        for m in reversed(u["msgs"]):
            if m["role"] == "user":
                preview = m["text"][:120]
                break
        out.append({"name": u["name"], "count": u["count"], "haldi_count": u["haldi_count"],
                    "first": u["first"], "last": u["last"], "files": len(u["files"]), "preview": preview})
    out.sort(key=lambda r: (r["last"] or "", -r["count"]), reverse=True)
    return out


HTML = r"""<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>LogsLocal</title>
<style>
*{box-sizing:border-box}
body{margin:0;height:100vh;display:flex;flex-direction:column;background:#12141a;color:#e8eaf0;font-family:"Segoe UI",system-ui,sans-serif}
.top{display:flex;gap:12px;align-items:center;padding:10px 16px;background:#1b1f27;border-bottom:1px solid #2a3040}
.brand{font-weight:700;letter-spacing:.5px}
#q{flex:1;max-width:320px;padding:8px 10px;border-radius:8px;border:1px solid #2f3646;background:#12151c;color:#e8eaf0;font:inherit}
.stats{margin-left:auto;color:#8b93a7;font-size:13px}
main{display:flex;flex:1;min-height:0}
.list{width:340px;overflow:auto;border-right:1px solid #2a3040;background:#151922}
.user-row{display:block;width:100%;text-align:left;background:none;border:0;border-bottom:1px solid #202634;padding:10px 14px;cursor:pointer;color:inherit;font:inherit}
.user-row:hover{background:#1c2230}
.user-row.active{background:#232b3d}
.uname{font-weight:600}
.meta,.preview{color:#8b93a7;font-size:12px;margin-top:4px}
.preview{color:#c3cad9;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.chat{flex:1;overflow:auto;padding:16px 20px;display:flex;flex-direction:column;gap:10px}
.chat-head{position:sticky;top:-16px;background:#151922;border:1px solid #2a3040;border-radius:10px;padding:8px 12px;margin-bottom:6px}
.msg{max-width:70%;padding:9px 12px;border-radius:14px;line-height:1.45;white-space:pre-wrap;word-break:break-word}
.msg.user{align-self:flex-end;background:#2f6df0;color:#fff;border-bottom-right-radius:3px}
.msg.haldi{align-self:flex-start;background:#232a38;color:#e8eaf0;border-bottom-left-radius:3px}
.time{display:block;font-size:11px;opacity:.75;margin-top:4px}
.empty{color:#8b93a7;margin:auto;text-align:center}
</style>
</head>
<body>
<header class="top">
  <div class="brand">LocalLogs</div>
  <input id="q" type="text" value="" placeholder="фильтр по имени">
  <div id="stats" class="stats"></div>
</header>
<main>
  <aside id="list" class="list"><div class="empty">загрузка…</div></aside>
  <section id="chat" class="chat"><div class="empty">Выберите пользователя слева</div></section>
</main>
<script>
const list=document.querySelector("#list"),chat=document.querySelector("#chat"),q=document.querySelector("#q");
let USERS=[],active="";
function esc(s){return String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;")}
function renderList(){
  const f=(q.value||"").trim().toLowerCase();
  const rows=USERS.filter(u=>!f||u.name.toLowerCase().includes(f));
  list.innerHTML=rows.length?rows.map(u=>'<button class="user-row'+(u.name===active?' active':'')+'" data-name="'+esc(u.name)+'">'+
    '<div class="uname">'+esc(u.name)+'</div>'+
    '<div class="meta">'+u.count+' сообщ. · '+u.files+' файлов · до '+(u.first||"").replace("T"," ").slice(0,16)+'</div>'+
    '<div class="preview">'+esc((u.preview||"").slice(0,120))+'</div></button>').join(""):'<div class="empty">нет записей</div>';
  list.querySelectorAll(".user-row").forEach(btn=>btn.addEventListener("click",()=>openChat(btn.dataset.name)));
}
async function openChat(name){
  active=name;renderList();
  const r=await fetch("/api/chat?name="+encodeURIComponent(name));const d=await r.json();
  let h='<div class="chat-head"><b>'+esc(d.user)+'</b> <span class="meta">'+d.count+' сообщ. · первое '+(d.first||"").replace("T"," ")+
    ' · последнее '+((d.last||"").replace("T"," "))+'</span></div>';
  h+=d.msgs.length?d.msgs.map(m=>'<div class="msg '+m.role+'">'+esc(m.text)+'<span class="time">'+(m.ts||"").replace("T"," ")+'</span></div>').join(""):'<div class="empty">пусто</div>';
  chat.innerHTML=h;chat.scrollTop=chat.scrollHeight;
}
q.addEventListener("input",renderList);
(async()=>{const r=await fetch("/api/data");USERS=await r.json();
document.querySelector("#stats").textContent=USERS.length+" пользователей";
renderList();if(USERS.length)openChat(USERS[0].name);})();
</script>
</body>
</html>"""


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send(self, body, ctype="application/json; charset=utf-8"):
        b = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        p = urlparse(self.path)
        if p.path == "/":
            return self.send(HTML, "text/html; charset=utf-8")
        if p.path == "/api/data":
            return self.send(json.dumps(users_payload(), ensure_ascii=False))
        if p.path == "/api/chat":
            name = parse_qs(p.query).get("name", [""])[0].strip()
            u = USERS.get(name.lower())
            msgs = sorted(u["msgs"], key=lambda m: m["ts"]) if u else []
            return self.send(json.dumps({"user": u["name"] if u else name, "count": u["count"] if u else 0,
                                         "first": u["first"] if u else "", "last": u["last"] if u else "",
                                         "msgs": msgs}, ensure_ascii=False))
        return self.send("not found", "text/plain; charset=utf-8")


def main():
    scan()
    print("LocalLogs | users=%d | port=%d" % (len(USERS), PORT))
    if os.getenv("HEADLESS") != "1":
        threading.Thread(target=lambda: webbrowser.open("http://127.0.0.1:%d" % PORT), daemon=True).start()
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()


if __name__ == "__main__":
    main()
