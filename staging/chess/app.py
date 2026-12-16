# -*- coding: utf-8 -*-
import json, os, sys, threading, time, webbrowser
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "8081"))           # 8081 — порт этого проекта
HEADLESS = os.getenv("HEADLESS") or ""
TIMEOUT = 45
MOVE_LIMIT = 60

W = "♔♕♖♗♘♙"
BD = ["♜","♞","♝","♛","♚","♝","♞","♜"] + ["♟"]*8 + [None]*32 + ["♙"]*8 + ["♖","♘","♗","♕","♔","♗","♘","♖"]
WAIT = "Ожидание второго игрока…"
PEND = "Ожидание подтверждения…"
lock = threading.Lock()
S = {"board": list(BD), "turn": 0, "status": WAIT, "last_move": None,
     "roles": {}, "inv": {}, "seen": {}, "invite": None,
     "clock": {"white": 0, "black": 0}, "t0": time.monotonic(), "over": False, "hist": []}

NAME = {"♔":"К","♚":"к","♕":"Ф","♛":"ф","♖":"Л","♜":"л","♗":"С","♝":"с","♘":"КН","♞":"кн","♙":"П","♟":"п"}

def color(ch): return 0 if ch in W else 1

def sq(r, c): return chr(97 + c) + str(8 - r)

def started():
    have = set(S["roles"].values())
    return "white" in have and "black" in have and not S["over"]

def maybe_start():
    have = set(S["roles"].values())
    if not ("white" in have and "black" in have): return   # нужны обе стороны
    if S.get("ready"): return          # партия уже идёт — не сбрасываем ход и таймер
    S["ready"] = True
    S["board"] = list(BD); S["turn"] = 0; S["over"] = False; S["last_move"] = None
    S["hist"] = []; S["clock"] = {"white": 0, "black": 0}
    S["t0"] = time.monotonic(); S["status"] = "Ход: Белые"

def targets(bd, r, c):
    ch = bd[r*8+c]; me = color(ch); out = []
    def at(rr, cc): return bd[rr*8+cc] if 0 <= rr < 8 and 0 <= cc < 8 else None
    def empty(rr, cc): return not at(rr, cc)
    def enemy(rr, cc):
        t = at(rr, cc); return bool(t) and color(t) != me
    def ray(dr, dc):
        rr, cc = r + dr, c + dc
        while 0 <= rr < 8 and 0 <= cc < 8:
            if not at(rr, cc): out.append(rr*8+cc)
            else:
                if color(at(rr, cc)) != me: out.append(rr*8+cc)
                break
            rr += dr; cc += dc
    D = [(-1,-1),(-1,1),(1,-1),(1,1)]; O = [(-1,0),(1,0),(0,-1),(0,1)]
    if ch in ("♘","♞"):
        for dr, dc in ((-2,-1),(-2,1),(2,-1),(2,1),(-1,-2),(-1,2),(1,-2),(1,2)):
            rr, cc = r + dr, c + dc
            if 0 <= rr < 8 and 0 <= cc < 8: out.append(rr*8+cc)
    elif ch in ("♔","♚"):
        for dr, dc in D + O:
            rr, cc = r + dr, c + dc
            if 0 <= rr < 8 and 0 <= cc < 8 and not enemy(rr, cc): out.append(rr*8+cc)
    elif ch in ("♗","♝"):
        for dr, dc in D: ray(dr, dc)
    elif ch in ("♖","♜"):
        for dr, dc in O: ray(dr, dc)
    elif ch in ("♕","♛"):
        for dr, dc in D + O: ray(dr, dc)
    if ch in ("♙","♟"):
        d = -1 if me == 0 else 1
        start = (r == 6) if me == 0 else (r == 1)
        if empty(r+d, c):
            out.append((r+d)*8+c)
            if start and empty(r+2*d, c): out.append((r+2*d)*8+c)
        for dc in (-1, 1):
            if enemy(r+d, c+dc): out.append((r+d)*8 + (c+dc))
    return out

def do_move(cid, r1, c1, r2, c2):
    bd = S["board"]
    if not started(): return
    role = S["roles"].get(cid)
    if role and (role == "white") != (S["turn"] == 0): return
    if not (0 <= r1 < 8 and 0 <= c1 < 8 and 0 <= r2 < 8 and 0 <= c2 < 8): return
    ch = bd[r1*8+c1]
    if not ch or color(ch) != S["turn"] or r2*8+c2 not in targets(bd, r1, c1): return
    dst = r2*8+c2; dest = bd[dst]; bd[dst] = ch; bd[r1*8+c1] = None
    S["hist"].append({"side": S["turn"], "from": sq(r1, c1), "to": sq(r2, c2),
                      "fig": NAME.get(ch, ""), "piece": ch, "cap": dest})
    if ch == "♙" and r2 == 0: bd[dst] = "♕"
    elif ch == "♟" and r2 == 7: bd[dst] = "♛"
    S["turn"] ^= 1; S["last_move"] = [r1, c1, r2, c2]
    if dest == "♚": S["status"] = "Победа белых!"; S["over"] = True
    elif dest == "♔": S["status"] = "Победа чёрных!"; S["over"] = True
    else: S["status"] = "Ход: Белые" if S["turn"] == 0 else "Ход: Чёрные"
    if role in ("white", "black"):
        S["clock"][role] += max(0, int(time.monotonic() - S["t0"]))
    S["t0"] = time.monotonic()

def drop(cid):
    S["roles"].pop(cid, None); S["seen"].pop(cid, None)
    have = set(S["roles"].values())
    if len(have) < 2:                     # второй игрок ушёл — партия снова не начата
        S["ready"] = False; S["status"] = WAIT

def move_left():
    return max(0, MOVE_LIMIT - int(time.monotonic() - S["t0"])) if started() else 0

def sweep():
    now = time.monotonic()
    for cid, role in list(S["roles"].items()):
        if now - S["seen"].get(cid, now) > TIMEOUT: drop(cid)
    maybe_start()
    if started() and move_left() <= 0:          # таймер хода живёт только внутри начатой партии
        side = "Белые" if S["turn"] == 0 else "Чёрные"
        S["over"] = True
        S["status"] = "Техническое поражение — %s не ходили за %d с." % (side, MOVE_LIMIT)

ANIMALS = [("лама","Розовая","#ff7eb6"), ("заяц","Серый","#a0a8b8"), ("енот","Синий","#6ea8fe"),
           ("бобр","Зелёный","#63e6be"), ("лис","Золотой","#ffd43b"), ("кот","Фиолетовый","#b197fc")]

def touch(cid, ip="", ua=""):
    """Вход в лобби: регистрация сессии (свободное животное и цвет), роль выбирает игрок кнопкой."""
    if not cid: return None
    import random
    cl = S.setdefault("clients", {})
    c = cl.get(cid)
    if c is None:                                   # новый клиент — свободное имя животного и цвет
        used = {v["animal"] for v in cl.values()}
        pool = [a for a in ANIMALS if a[0] not in used] or ANIMALS
        animal, color_name, hexc = random.choice(pool)
        c = cl[cid] = {"cid": cid, "animal": animal, "color": color_name, "hex": hexc}
    c["ip"] = ip; c["ua"] = ua; c["seen"] = time.monotonic()
    return S["roles"].get(cid)                     # роль не назначаем — остаётся None до нажатия кнопки

def reset_game():
    S["roles"].clear()                    # стороны сбрасываются, S["clients"] не трогаем
    S["board"] = list(BD); S["turn"] = 0; S["last_move"] = None
    S["clock"] = {"white": 0, "black": 0}; S["over"] = False; S["hist"] = []
    S["ready"] = False; S["status"] = WAIT

def cur_time():
    return int(time.monotonic() - S["t0"]) if started() else 0

def snapshot(role=None, cid=None):
    have = set(S["roles"].values())
    cl = S.setdefault("clients", {})
    now = time.monotonic()
    for dead in [c for c, v in cl.items() if now - v.get("seen", 0) > TIMEOUT * 3]:
        cl.pop(dead, None)                      # отключившиеся — убираем из списка сессий
    players = [{"cid": c["cid"], "animal": c["animal"], "color": c["color"], "hex": c["hex"],
                "name": c["color"] + " " + c["animal"], "ip": c.get("ip", ""), "ua": c.get("ua", ""),
                "role": S["roles"].get(c["cid"]), "online": now - c.get("seen", 0) <= TIMEOUT}
               for c in sorted(cl.values(), key=lambda x: x["animal"])]
    sides = {r: cid for cid, r in S["roles"].items() if r in ("white", "black")}
    return {"board": S["board"], "turn": S["turn"], "status": S["status"],
            "last_move": S["last_move"], "role": role, "me_cid": cid or "",
            "me": dict(cl[cid], name=cl[cid]["color"] + " " + cl[cid]["animal"]) if cid in cl else None,
            "taken": [s for s in ("white", "black") if s in have],
            "clock": dict(S["clock"]), "cur": cur_time(), "over": S["over"],
            "hist": list(S["hist"]), "players": players, "sides": sides, "started": started()}

class Handler(BaseHTTPRequestHandler):
    def send(self, obj, ct="application/json; charset=utf-8"):
        b = obj.encode("utf-8") if isinstance(obj, str) else json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(200); self.send_header("Content-Type", ct); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)

    def do_GET(self):
        u = urlparse(self.path); q = parse_qs(u.query)
        if u.path == "/": return self.send(PAGE, "text/html; charset=utf-8")
        cid = (q.get("cid") or [""])[0]
        ip = self.headers.get("X-Forwarded-For", "").split(",")[0].strip() or self.client_address[0]
        ua = self.headers.get("User-Agent", "")
        with lock:
            sweep()
            role = touch(cid, ip, ua)
            snap = snapshot(role, cid)          # "me" отдаёт snapshot по cid
            return self.send(snap)

    def do_POST(self):
        u = urlparse(self.path)
        if u.path != "/api/action": return self.send({"error": "not found"})
        n = int(self.headers.get("Content-Length") or 0)
        try: body = json.loads(self.rfile.read(n).decode("utf-8")) if n else {}
        except ValueError: body = {}
        cid = str(body.get("cid") or ""); typ = str(body.get("type") or "")
        ip = self.headers.get("X-Forwarded-For", "").split(",")[0].strip() or self.client_address[0]
        ua = self.headers.get("User-Agent", "")
        with lock:
            sweep()
            role = touch(cid, ip, ua)
            if typ == "move":
                do_move(cid, int(body.get("r1", 0)), int(body.get("c1", 0)), int(body.get("r2", 0)), int(body.get("c2", 0)))
            elif typ == "reset":
                reset_game()
            elif typ == "leave" and not started():
                drop(cid)
            elif typ == "side" and not started():
                side = str(body.get("side") or "")
                owner = next((c for c, r in S["roles"].items() if r == side), None)
                if side in ("white", "black") and (owner is None or owner == cid):
                    S["roles"][cid] = side          # сторона свободна или уже твоя
                    have = set(S["roles"].values())
                    maybe_start()                   # обе стороны — старт партии
                    if len(have) < 2: S["status"] = WAIT   # занята только одна сторона
            return self.send(snapshot(role, cid))

    def log_message(self, *a): pass

PAGE = """<!doctype html><html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,user-scalable=no"><title>Шахматы</title><style>
*{box-sizing:border-box;margin:0}body{font-family:system-ui,sans-serif;background:#23242c;color:#eef;padding:12px;display:flex;flex-direction:column;align-items:center;gap:12px}#bar{display:flex;align-items:center;justify-content:space-between;gap:10px;width:100%;max-width:440px}#st{font-weight:700;font-size:16px;flex:1}.me{font-size:12px;font-weight:700;padding:5px 9px;border-radius:8px;background:#3a4050;color:#ffd23f;white-space:nowrap}button{border:0;border-radius:8px;padding:9px 14px;background:#ffd23f;color:#23242c;font-weight:700;cursor:pointer}
[hidden]{display:none}#lobby,#clock{display:flex;align-items:center;gap:8px;width:min(100%,440px);padding:10px;border-radius:8px;background:#2f3340}.lt{flex:1;font-size:13px;font-weight:700;line-height:1.3}#lobby{border-left:3px solid #ffd23f}button.g{background:#5a6070;color:#eef}
#clock{padding:8px;gap:8px}#col{width:min(100%,440px);padding:12px 10px;border-radius:8px;background:#3a4050;color:#ffd23f;font-weight:700;font-size:20px;text-align:center}.ck{flex:1;display:flex;justify-content:space-between;align-items:center;padding:7px 10px;border-radius:8px;background:#23242c;font-size:13px;font-weight:700;color:#9aa1b5}.ck.on{background:#3a4050;color:#eef;box-shadow:inset 0 0 0 2px #ffd23f}
#bd{width:min(100%,440px);aspect-ratio:1/1;display:grid;grid-template-columns:repeat(8,1fr);grid-template-rows:repeat(8,1fr);touch-action:none;user-select:none;border-radius:6px;overflow:hidden}
.c{min-width:0;min-height:0;display:flex;align-items:center;justify-content:center;cursor:pointer;position:relative;overflow:hidden}.l{background:#4a5062}.w{background:#c8cbd8}.sel{box-shadow:inset 0 0 0 3px #ffd23f}.lm{box-shadow:inset 0 0 0 3px #7fd0ff}.dot::after{content:"";position:absolute;width:30%;height:30%;border-radius:50%;background:#ffd23f;opacity:.8}
.p{font-size:min(7vw,36px);line-height:1;pointer-events:none;-webkit-text-stroke:.05em;paint-order:stroke fill}.pw{color:#f4f6fb;-webkit-text-stroke-color:#12151c}.pb{color:#0a0c11;-webkit-text-stroke-color:#e8ecf6}
#lg{width:min(100%,440px);max-height:180px;overflow-y:auto;padding:10px;border-radius:8px;background:#2f3340;display:flex;flex-direction:column;gap:6px}.li{display:flex;gap:8px;font-size:13px;font-weight:700;line-height:1.4}.ln{color:#ffd23f;min-width:26px}.le{font-size:13px;color:#9aa1b5}.lc{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:6px 8px;border-radius:8px;background:#23242c;font-size:13px;font-weight:700;color:#eef}
</style></head><body><div id="bar"><span id="st">Ожидание второго игрока…</span><span id="me"></span><button data-act="reset" id="new">Новая игра</button></div><div id="clock"></div><div id="lobby"></div><div id="col" hidden></div><div id="bd"></div><div id="lg" hidden></div><script>
const W="♔♕♖♗♘♙",SOL={"♙":"♟","♖":"♜","♗":"♝","♕":"♛","♔":"♚"},BD=document.getElementById("bd"),ST=document.getElementById("st"),LB=document.getElementById("lobby"),CK=document.getElementById("clock"),ME=document.getElementById("me"),CP=document.getElementById("col"),LG=document.getElementById("lg");
const MOVE_LIMIT=60;
let st=null,sel=-1,tg=[];
function col(ch){return ch&&W.includes(ch)?0:1}
function glyph(ch){return col(ch)===0?(SOL[ch]||ch):ch}
function targets(bd,r,c){const ch=bd[r*8+c];if(!ch)return[];const me=col(ch),o=[];
const at=(rr,cc)=>(rr<0||rr>7||cc<0||cc>7)?null:bd[rr*8+cc];
const empty=(rr,cc)=>!at(rr,cc);
const enemy=(rr,cc)=>{const t=at(rr,cc);return !!t&&col(t)!==me};
const ray=(dr,dc)=>{let rr=r+dr,cc=c+dc;while(rr>=0&&rr<=7&&cc>=0&&cc<=7){if(!at(rr,cc))o.push(rr*8+cc);else{if(col(at(rr,cc))!==me)o.push(rr*8+cc);break}rr+=dr;cc+=dc}};
const D=[[-1,-1],[-1,1],[1,-1],[1,1]],O=[[-1,0],[1,0],[0,-1],[0,1]];
if(ch==="♘"||ch==="♞"){[[-2,-1],[-2,1],[2,-1],[2,1],[-1,-2],[-1,2],[1,-2],[1,2]].forEach(p=>{const rr=r+p[0],cc=c+p[1];if(rr>=0&&rr<=7&&cc>=0&&cc<=7)o.push(rr*8+cc)});return o}
if(ch==="♔"||ch==="♚"){D.concat(O).forEach(p=>{const rr=r+p[0],cc=c+p[1];if(rr>=0&&rr<=7&&cc>=0&&cc<=7&&!enemy(rr,cc))o.push(rr*8+cc)});return o}
if(ch==="♗"||ch==="♝"){D.forEach(p=>ray(p[0],p[1]));return o}
if(ch==="♖"||ch==="♜"){O.forEach(p=>ray(p[0],p[1]));return o}
if(ch==="♕"||ch==="♛"){D.concat(O).forEach(p=>ray(p[0],p[1]));return o}
const d=me?1:-1,start=me?(r===1):(r===6);
if(empty(r+d,c)){o.push((r+d)*8+c);if(start&&empty(r+2*d,c))o.push((r+2*d)*8+c)}
[-1,1].forEach(dc=>{if(enemy(r+d,c+dc))o.push((r+d)*8+(c+dc))});return o}
function render(){let h="";const L=st.last_move?[st.last_move[0]*8+st.last_move[1],st.last_move[2]*8+st.last_move[3]]:[-1,-1];
for(let i=0;i<64;i++){const r=i>>3,c=i%8;let k="c"+(((r+c)%2)?" l":" w");
if(sel===i)k+=" sel";if(tg.indexOf(i)>=0)k+=" dot";if(L[0]===i||L[1]===i)k+=" lm";
const ch=st.board[i];let p="";if(ch)p='<span class="p '+(col(ch)===0?"pw":"pb")+'">'+glyph(ch)+"</span>";
h+='<div class="'+k+'" data-i="'+i+'">'+p+"</div>"}
BD.innerHTML=h;ST.textContent=st.status;ME.innerHTML=st.me?'Ты: '+tagOf(st.me):"";CP.hidden=!st.role;CP.textContent=st.role==="white"?"Ваш цвет: Белые":"Ваш цвет: Чёрные"}
function fmt(s){const m=Math.floor(s/60),r=s%60;return m+":"+String(r).padStart(2,"0")}
function clocks(){const c=st.clock||{white:0,black:0},side=st.turn===0?"white":"black";let h="";
["white","black"].forEach(k=>{const on=k===side&&!st.over;let t=c[k]||0;if(on)t+=st.cur||0;const mine=st.role===k;
const lf=Math.max(0,MOVE_LIMIT-(st.cur||0));
h+='<div class="ck'+(on?" on":"")+'"><span>'+(k==="white"?"Белые":"Чёрные")+(mine?' <b>· ты</b>':"")+'</span><span>'+fmt(t)+(on?' <b style="color:#ff8f5e">'+lf+"с</b>":"")+"</span></div>"});
CK.innerHTML=h}
function tagOf(p){const n=(p&&(p.name||(p.color?p.color+" ":"")+p.animal))||"—";return '<span style="color:'+((p&&p.hex)||"#ffd23f")+'">'+n+"</span>"}
function mem(cid){const pl=st.players||[];for(const p of pl)if(p.cid===cid)return p;return null}
function owner(k){const v=(st.sides||{})[k];return typeof v==="object"?v:(typeof v==="string"?mem(v):null)}
function lobby(){let h="",t=st.role,show=!st.started||st.over;const pl=st.players||[];
let on=0;pl.forEach(p=>{if(p.online!==false)on++});
h+='<div class="lc"><span>Активные сессии</span><span>'+on+" / "+pl.length+"</span></div>";
pl.forEach(p=>{let s="";["white","black"].forEach(k=>{const o=owner(k);if(o&&o.cid===p.cid)s=k==="white"?"Белые":"Чёрные"});
const mine=p.cid===st.me_cid,live=p.online!==false;
h+='<div class="lc"><span>'+tagOf(p)+(mine?' <b style="color:#ffd23f">· ты</b>':"")+"</span><span>"+(s||"—")+"</span></div>";
h+='<div class="le" style="padding:2px 8px;font-size:12px;word-break:break-all">'+(p.ip||"—")+" · "+(live?"онлайн":"офлайн")+'<br><span style="color:#63e6be">Браузер:</span> '+(p.ua||"—")+"</div>"});
if(show){["white","black"].forEach(k=>{const nm=k==="white"?"Играть за Белых":"Играть за Чёрных",o=owner(k),mine=t===k;
let lab=o?tagOf(o)+(mine?' <b style="color:#23242c">· ты</b>':""):nm,dis=o&&!mine?" disabled":"";
h+='<button data-act="side" data-side="'+k+'"'+dis+' style="'+(mine?"background:#7fd0ff":o?"background:#5a6070;color:#9aa1b5":"background:#ffd23f")+'">'+lab+"</button>"});
if(t)h+='<button data-act="leave" class="g">Выйти из лобби</button>'}
LB.innerHTML=h;LB.hidden=!h}
function log(){const h=st.hist||[];let s="",n=0;
h.forEach(m=>{if(m.side===0)n++;s+='<div class="li"><span class="ln">'+(m.side===0?n+".":"")+'</span><span>'+m.fig+" "+m.from+"→"+m.to+(m.cap?" ×"+glyph(m.cap):"")+"</span></div>"});
const cap=sd=>h.filter(m=>m.side===sd&&m.cap).map(m=>glyph(m.cap)).join(" ");
LG.innerHTML='<span class="le">Ходы</span>'+s+'<div class="lc"><span>Взяли белые:</span><span>'+(cap(0)||"—")+'</span></div><div class="lc"><span>Взяли чёрные:</span><span>'+(cap(1)||"—")+"</span></div>";
LG.hidden=!h.length;LG.scrollTop=LG.scrollHeight}
function load(s){st=s;render();clocks();lobby();log()}
function poll(){fetch("/api/state?cid="+encodeURIComponent(CID)).then(r=>r.json()).then(load)}
function act(o){o.cid=CID;fetch("/api/action",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(o)}).then(r=>r.json()).then(s=>{if(o.type==="move"){sel=-1;tg=[]}load(s)})}
function mv(r2,c2){const r1=sel>>3,c1=sel%8;act({type:"move",r1:r1,c1:c1,r2:r2,c2:c2})}
let CID=sessionStorage.getItem("cid");
if(!CID){CID=Math.random().toString(36).slice(2)+Date.now().toString(36);sessionStorage.setItem("cid",CID)}
BD.addEventListener("click",e=>{const el=e.target.closest("[data-i]");if(!el)return;const i=+el.dataset.i,r=i>>3,c=i%8;
if(sel>=0&&tg.indexOf(i)>=0)return mv(r,c);
const p=st.board[i],myCol=st.role==="white"?0:1;
if(!st.role)return;
if(p&&col(p)!==myCol)return;
sel=p?i:-1;tg=sel>=0?targets(st.board,r,c):[];render()});
document.addEventListener("click",e=>{const b=e.target.closest("[data-act]");if(!b||b.disabled)return;
const o={type:b.dataset.act};if(b.dataset.side)o.side=b.dataset.side;act(o)});
poll();setInterval(poll,1000);
</script></body></html>"""

if __name__ == "__main__":
    server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    URL = "http://127.0.0.1:%d" % PORT          # 8081
    if os.getenv("HEADLESS") != "1":            # браузер только без HEADLESS=1
        threading.Timer(0.4, lambda: webbrowser.open(URL)).start()
    print("Chess on http://%s:%d  (браузер: %s)" % (HOST, PORT, URL))
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()
