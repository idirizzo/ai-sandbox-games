import http.server, json, os, threading, time, urllib.parse

HTML = r"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Кот против Танка</title>
</head>
<body style="margin:0;background:#0f1115;color:#fff;font-family:monospace;display:flex;flex-direction:column;align-items:center">

<div id="stats" style="width:100%;max-width:600px;box-sizing:border-box;margin-top:14px;padding:8px 12px;background:#22262e;border-radius:10px;font-size:13px;line-height:1.6">
Уровень: <span id="lvl">1</span> &nbsp; Время: <span id="sec">0</span> с<br>
Скорость пуль: <span id="spd">x1.00</span><br>
Рекорд: <span id="best">0</span> с &nbsp; Онлайн: <span id="online">0</span><br>
Вы: <input id="nick" placeholder="Твоё имя" maxlength="16" style="background:#2a2f38;color:#fff;border:0;border-radius:6px;padding:4px 8px;font-family:monospace;font-size:13px;width:150px">
(<span id="os">...</span>)</div>

<canvas id="c" width="600" height="360" style="width:100%;max-width:600px;background:#181a1f;border-radius:12px;margin-top:10px;touch-action:none"></canvas>

<div id="btns" style="display:flex;gap:8px;width:100%;max-width:600px;margin:10px 0">
<button data-dir="up">&#9650;</button><button data-dir="down">&#9660;</button>
<button data-dir="left">&#9668;</button><button data-dir="right">&#9658;</button>
<button data-act="restart">Рестарт</button></div>

<div id="plist" style="width:100%;max-width:600px;box-sizing:border-box;margin-bottom:16px;padding:8px 12px;background:#22262e;border-radius:10px;font-size:13px;line-height:1.7">...</div>

<style>#btns button{flex:1;font-size:26px;padding:14px 0;border:0;border-radius:10px;background:#2a2f38;color:#fff;touch-action:none;user-select:none;-webkit-user-select:none}</style>

<script>
const c=document.getElementById('c'),x=c.getContext('2d');
const BASE_R=14,CAT_SP=260,TANK_SP=160,SHELL_SP=380; // пикселей в секунду
let cat,tank,b=[],held={},over=false,startTime=0,lastTime=0,ft=0,sec=0,lvl=1,msg='',msgT=0;

function reset(){
 startTime=performance.now();lastTime=performance.now();
 sec=0;lvl=1;cat={x:140,y:180,r:BASE_R};tank={x:570,y:60,d:1};b=[];ft=0;over=false;msg='';msgT=0;
 document.getElementById('sec').textContent=0;document.getElementById('lvl').textContent=1;}

document.querySelectorAll('[data-dir]').forEach(el=>{const d=el.dataset.dir;
 el.addEventListener('pointerdown',e=>{e.preventDefault();held[d]=1});
 ['pointerup','pointercancel'].forEach(t=>el.addEventListener(t,()=>delete held[d]))});
document.querySelectorAll('[data-act="restart"]').forEach(el=>el.addEventListener('click',reset));

const K={ArrowUp:'up',ArrowDown:'down',ArrowLeft:'left',ArrowRight:'right'};
addEventListener('keydown',e=>{if(K[e.key]){held[K[e.key]]=1;e.preventDefault()}});
addEventListener('keyup',e=>{if(K[e.key])delete held[K[e.key]]});

function shellSpeed(){return SHELL_SP*(1+(lvl-1)*0.25)} // ускорение пуль каждые 10 секунд (уровень)

function step(dt){ // dt в секундах, ограничен 0.05
 sec=Math.floor((performance.now()-startTime)/1000);
 cat.r=BASE_R+Math.floor(sec/5);
 let dx=(held.right?1:0)-(held.left?1:0),dy=(held.down?1:0)-(held.up?1:0);
 cat.x=Math.max(cat.r,Math.min(600-cat.r,cat.x+dx*CAT_SP*dt));
 cat.y=Math.max(cat.r,Math.min(360-cat.r,cat.y+dy*CAT_SP*dt));
 tank.y+=tank.d*TANK_SP*(1+(lvl-1)*0.25)*dt;
 if(tank.y<40){tank.y=40;tank.d=1}if(tank.y>320){tank.y=320;tank.d=-1}
 ft+=dt*1000;const iv=Math.max(350,1500-(lvl-1)*220);
 if(ft>iv){ft=0;b.push({x:tank.x-34,y:tank.y})}
 b.forEach(s=>{s.x-=shellSpeed()*dt;if(Math.hypot(s.x-cat.x,s.y-cat.y)<cat.r+6)over=true});
 b=b.filter(s=>s.x>-10);
 const nl=Math.floor(sec/10)+1;
 if(nl>lvl){lvl=nl;document.getElementById('lvl').textContent=lvl;
  document.getElementById('spd').textContent='x'+(shellSpeed()/SHELL_SP).toFixed(2);
  msg='⚡ Уровень '+nl+': пули ускорены до x'+(shellSpeed()/SHELL_SP).toFixed(2)+'!';msgT=performance.now()}
}

function draw(){
 x.clearRect(0,0,600,360);
 x.fillStyle='#e04a3d';x.fillRect(tank.x-13,tank.y-17,26,34);x.fillRect(tank.x-32,tank.y-3,20,6);
 b.forEach(s=>{x.fillStyle='#f5c542';x.beginPath();x.arc(s.x,s.y,6,0,7);x.fill()});
 x.fillStyle='#4cd07a';x.beginPath();x.arc(cat.x,cat.y,cat.r,0,7);x.fill();
 for(const s of[-1,1]){x.beginPath();x.moveTo(cat.x+s*3,cat.y-cat.r+5);x.lineTo(cat.x+s*12,cat.y-cat.r+5);x.lineTo(cat.x+s*7,cat.y-cat.r-4);x.closePath();x.fill()}
 if(msg&&performance.now()-msgT<2500){const w=x.measureText(msg).width+40;
  x.fillStyle='#f5c542';x.fillRect(300-w/2,58,w,34);x.fillStyle='#1a1c20';x.font='bold 16px monospace';
  x.textAlign='center';x.fillText(msg,300,80);x.textAlign='left'}
 if(over){x.textAlign='center';x.font='bold 26px monospace';x.fillStyle='#ff5a4d';x.fillText('Игра окончена',300,170);
  x.font='18px monospace';x.fillStyle='#cfd3da';x.fillText('нажми Рестарт · рекорд: '+sec+' с',300,200);x.textAlign='left'}
}

function loop(now){requestAnimationFrame(loop);const dt=Math.min((now-lastTime)/1000,0.05);lastTime=now;if(!over)step(dt);draw()}
reset();loop(performance.now());

const nick=document.getElementById('nick');
nick.value=localStorage.getItem("cat_nick")||"";
nick.addEventListener('input',()=>localStorage.setItem("cat_nick",nick.value.trim()));
nick.addEventListener('change',syncStats);
addEventListener('keydown',e=>{if(e.key==='Enter'&&document.activeElement===nick)syncStats()});

function dev(){const br=(navigator.userAgentData?.brands||[])[0]?.brand;
 return navigator.platform+' · '+screen.width+'x'+screen.height+(br?' · '+br:'')}

function syncStats(){
 document.getElementById('sec').textContent=sec;
 fetch('/api/ping?best='+sec+'&dev='+encodeURIComponent(dev())+'&name='+encodeURIComponent(nick.value.trim())).then(r=>{if(!r.ok)throw new Error('HTTP '+r.status);return r.json()}).then(d=>{
  document.getElementById('os').textContent=d.me.os;
  document.getElementById('online').textContent=d.online;
  document.getElementById('best').textContent=d.best;
  document.getElementById('plist').innerHTML=d.players.map(p=>{const label=p.name||p.ip||"Игрок";
   return (p.online?'🟢':'🔴')+' '+label+' ['+p.ip+'] ('+p.dev+') — рекорд: '+p.best+' с'+(p.online?'':' (был '+p.last_time+')')}).join('<br>');
 }).catch(e=>{document.getElementById('os').textContent='Ошибка API: '+(e.message||e)});
}
syncStats();setInterval(syncStats,2500);
</script>
</body>
</html>"""

BYTES = HTML.encode()
FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "players.json")
LOCK = threading.Lock()
LOCAL_IPS = ("0.0.0.0", "::1", "[::1]", "localhost", "0:0:0:0:0:0:0:1")


def norm_ip(ip):
    return str(ip).lower().strip("[]").rstrip(".")


def is_local(ip, os_name="", dev_info=""):
    """Локальный игрок / ПК: 127.0.0.1, ::1 или Windows-платформа."""
    return (norm_ip(ip) in LOCAL_IPS or norm_ip(ip) == "0"
            or "windows" in os_name.lower() or "win32" in dev_info.lower())


def load():
    try:
        with LOCK, open(FILE, encoding="utf-8") as f: data = json.load(f)
    except Exception: return {}
    if not isinstance(data, dict): return {}
    for k in [k for k, v in data.items() if isinstance(v, dict) and is_local(k, v.get("os", ""), v.get("dev", ""))]:
        del data[k]  # вычищаем локаль/ПК из файла при загрузке
    return data


def save(data):
    try:
        with LOCK, open(FILE, "w", encoding="utf-8") as f: json.dump(data, f, ensure_ascii=False, indent=1)
    except Exception: pass


PLAYERS = load()


def detect_os(headers):
    hay = (headers.get("Sec-CH-UA-Platform") or "").lower() + " | " + headers.get("User-Agent", "").lower()
    for name in ("android", "iphone", "ipad", "mac", "linux"):
        if name in hay: return name.capitalize() if name != "android" else "Android"
    return "Unknown"


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            if self.path.startswith("/api/ping"):
                q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
                ip = self.client_address[0]
                best_val = int((q.get("best") or ["0"])[0] or 0)
                dev_info = (q.get("dev") or ["?"])[0] or "?"
                name = urllib.parse.unquote_plus((q.get("name") or [""])[0]).strip()[:16]
                os_name = detect_os(self.headers)
                now = time.time()
                if is_local(ip, os_name, dev_info):  # локаль/ПК — не сохраняем и чистим файл
                    for k in list(PLAYERS):
                        v = PLAYERS[k]
                        if not isinstance(v, dict) or is_local(k, v.get("os", ""), v.get("dev", "")): del PLAYERS[k]
                    save(PLAYERS)
                else:
                    old = PLAYERS.get(ip, {}) if isinstance(PLAYERS.get(ip), dict) else {}
                    saved_name = name or old.get("name", "")
                    p = {"ip": ip, "name": saved_name, "os": os_name, "dev": dev_info,
                         "best": max(int(old.get("best", 0)), best_val),
                         "last_seen": now, "last_time": time.strftime("%d.%m %H:%M")}
                    PLAYERS[ip] = p
                    save(PLAYERS)
                real = {k: v for k, v in PLAYERS.items()
                        if isinstance(v, dict) and not is_local(k, v.get("os", ""), v.get("dev", ""))}
                online = sum(1 for v in real.values() if now - v["last_seen"] <= 8)
                best_all = max([v["best"] for v in real.values()] or [0])
                order = sorted(real.values(), key=lambda v: (-v["best"], v["ip"]))
                body = json.dumps({"me": p, "online": online, "best": best_all,
                                   "players": [{**v, "name": v.get("name") or v["ip"],
                                                 "online": now - v["last_seen"] <= 8} for v in order]}).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Cache-Control", "no-store")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(BYTES)))
            self.send_header("Connection", "close")
            self.end_headers()
            self.wfile.write(BYTES)
        except Exception: pass

    def log_message(self, *a): pass


if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
