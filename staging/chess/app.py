import json, threading
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

W = "♔♕♖♗♘♙"
BD = ["♜","♞","♝","♛","♚","♝","♞","♜"] + ["♟"]*8 + [None]*32 + ["♙"]*8 + ["♖","♘","♗","♕","♔","♗","♘","♖"]
lock = threading.Lock()
S = {"board": list(BD), "turn": 0, "status": "Ход: Белые", "last_move": None}

def color(ch): return 0 if ch in W else 1

def targets(bd, r, c):
    ch = bd[r*8+c]; me = color(ch); out = []
    def free(rr, cc):
        if not (0 <= rr < 8 and 0 <= cc < 8): return False
        t = bd[rr*8+cc]
        return not t or color(t) != me
    def add(rr, cc):
        if not free(rr, cc): return False
        out.append(rr*8+cc); return not bd[rr*8+cc]
    D = [(-1,-1),(-1,1),(1,-1),(1,1)]; O = [(-1,0),(1,0),(0,-1),(0,1)]
    if ch in ("♘","♞"):
        for dr, dc in ((-2,-1),(-2,1),(2,-1),(2,1),(-1,-2),(-1,2),(1,-2),(1,2)): add(r+dr, c+dc)
    else:
        dirs = D if ch in ("♗","♝") else O if ch in ("♖","♜") else D + O
        if ch in ("♔","♚"):
            for dr, dc in dirs: add(r+dr, c+dc)
        else:
            d = -1 if me == 0 else 1
            if free(r+d, c) and add(r+d, c):
                if (me == 0 and r == 6) or (me == 1 and r == 1): add(r+2*d, c)
            for dc in (-1, 1): add(r+d, c+dc)
    return out

def do_move(r1, c1, r2, c2):
    bd = S["board"]
    if not (0 <= r1 < 8 and 0 <= c1 < 8 and 0 <= r2 < 8 and 0 <= c2 < 8): return
    ch = bd[r1*8+c1]
    if not ch or color(ch) != S["turn"] or r2*8+c2 not in targets(bd, r1, c1): return
    dst = r2*8+c2; dest = bd[dst]; bd[dst] = ch; bd[r1*8+c1] = None
    if ch == "♙" and r2 == 0: bd[dst] = "♕"
    elif ch == "♟" and r2 == 7: bd[dst] = "♛"
    S["turn"] ^= 1; S["last_move"] = [r1, c1, r2, c2]
    if dest == "♚": S["status"] = "Победа белых!"
    elif dest == "♔": S["status"] = "Победа чёрных!"
    else: S["status"] = "Ход: Белые" if S["turn"] == 0 else "Ход: Чёрные"

class Handler(BaseHTTPRequestHandler):
    def send(self, obj, ct="application/json; charset=utf-8"):
        b = obj.encode("utf-8") if isinstance(obj, str) else json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(200); self.send_header("Content-Type", ct); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)

    def do_GET(self):
        u = urlparse(self.path); q = parse_qs(u.query)
        with lock:
            if u.path == "/": return self.send(PAGE, "text/html; charset=utf-8")
            if u.path != "/api/state" and u.path == "/api/reset":
                S["board"] = list(BD); S["turn"] = 0; S["status"] = "Ход: Белые"; S["last_move"] = None
            elif u.path == "/api/move": do_move(int(q["r1"][0]), int(q["c1"][0]), int(q["r2"][0]), int(q["c2"][0]))
            return self.send(S)

    def log_message(self, *a): pass

PAGE = """<!doctype html><html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,user-scalable=no"><title>Шахматы</title><style>
*{box-sizing:border-box;margin:0}body{font-family:system-ui,sans-serif;background:#23242c;color:#eef;padding:12px;display:flex;flex-direction:column;align-items:center;gap:12px}#bar{display:flex;align-items:center;justify-content:space-between;gap:10px;width:100%;max-width:440px}#st{font-weight:700;font-size:16px}button{border:0;border-radius:8px;padding:9px 14px;background:#ffd23f;color:#23242c;font-weight:700}
#bd{width:100%;max-width:440px;aspect-ratio:1;display:grid;grid-template-columns:repeat(8,1fr);touch-action:none;user-select:none;border-radius:6px;overflow:hidden}.c{display:flex;align-items:center;justify-content:center;font-size:min(7vw,36px);cursor:pointer;position:relative}.l{background:#4a5062}.w{background:#c8cbd8}.sel{box-shadow:inset 0 0 0 3px #ffd23f}.lm{box-shadow:inset 0 0 0 3px #7fd0ff}.dot::after{content:"";position:absolute;width:30%;height:30%;border-radius:50%;background:#ffd23f;opacity:.8}
</style></head><body><div id="bar"><span id="st">Ход: Белые</span><button id="new">Новая игра</button></div><div id="bd"></div><script>
const W="♔♕♖♗♘♙",BD=document.getElementById("bd"),ST=document.getElementById("st");
let st=null,sel=-1,tg=[],last="";
function col(ch){return ch&&W.includes(ch)?0:1}
function targets(bd,r,c){const ch=bd[r*8+c];if(!ch)return[];const me=col(ch),o=[];
const free=(rr,cc)=>{if(rr<0||rr>7||cc<0||cc>7)return false;const t=bd[rr*8+cc];return !t||col(t)!==me};
const add=(rr,cc)=>free(rr,cc)?(o.push(rr*8+cc),!bd[rr*8+cc]):false;
const D=[[-1,-1],[-1,1],[1,-1],[1,1]],O=[[-1,0],[1,0],[0,-1],[0,1]];
if(ch==="♘"||ch==="♞"){[[-2,-1],[-2,1],[2,-1],[2,1],[-1,-2],[-1,2],[1,-2],[1,2]].forEach(p=>add(r+p[0],c+p[1]));return o}
const dirs=ch==="♗"||ch==="♝"?D:ch==="♖"||ch==="♜"?O:D.concat(O);
if(ch==="♔"||ch==="♚"){dirs.forEach(p=>add(r+p[0],c+p[1]));return o}
const d=me?1:-1;
if(free(r+d,c)&&add(r+d,c)){if(me?(r===1):(r===6))add(r+2*d,c)}
[-1,1].forEach(dc=>add(r+d,c+dc));return o}
function render(){let h="";const L=st.last_move?[st.last_move[0]*8+st.last_move[1],st.last_move[2]*8+st.last_move[3]]:[-1,-1];
for(let i=0;i<64;i++){const r=i>>3,c=i%8;let k="c"+(((r+c)%2)?" l":" w");
if(sel===i)k+=" sel";if(tg.indexOf(i)>=0)k+=" dot";if(L[0]===i||L[1]===i)k+=" lm";
h+='<div class="'+k+'" data-i="'+i+'">'+(st.board[i]||"")+"</div>"}
BD.innerHTML=h;ST.textContent=st.status}
function load(s){last=JSON.stringify(s);st=s;render()}
function poll(){fetch("/api/state").then(r=>r.json()).then(load)}
function mv(r2,c2){const r1=sel>>3,c1=sel%8;fetch("/api/move?r1="+r1+"&c1="+c1+"&r2="+r2+"&c2="+c2).then(r=>r.json()).then(s=>{sel=-1;tg=[];load(s)})}
BD.addEventListener("click",e=>{const el=e.target.closest("[data-i]");if(!el)return;const i=+el.dataset.i,r=i>>3,c=i%8;
if(sel>=0&&tg.indexOf(i)>=0)return mv(r,c);
sel=st.board[i]?i:-1;tg=sel>=0?targets(st.board,r,c):[];render()});
document.getElementById("new").addEventListener("click",()=>fetch("/api/reset").then(r=>r.json()).then(s=>{sel=-1;tg=[];load(s)}));
poll();setInterval(poll,1500);
</script></body></html>"""

if __name__ == "__main__":
    server = ThreadingHTTPServer(("0.0.0.0", 8081), Handler)
    print("http://127.0.0.1:8081")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()
