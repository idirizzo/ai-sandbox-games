# Cat Tank v3 — кот, танк и пули. Файлы: app.py + run.bat.
import json, os, threading, time
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

HERE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(HERE, "players.json")
LOCK = threading.Lock()
LOCAL = ("0.0.0.0", "::1", "localhost")


def is_local(ip, dev=""):
    d = (dev or "").lower()
    return ip in LOCAL or "windows" in d or "win32" in d


def load():
    try:
        with open(DB, encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def save(d):
    tmp = DB + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False)
    os.replace(tmp, DB)


class Handler(BaseHTTPRequestHandler):

    def log_message(self, *a): pass

    def send(self, body, ctype):
        b = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(200)
        self.send_header("Content-Type", ctype + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        u = urlparse(self.path)
        if u.path in ("/", "/index.html"):
            return self.send(HTML, "text/html")
        if u.path != "/api/ping":
            return self.send("{}", "application/json")
        q = parse_qs(u.query)
        ip = self.client_address[0] or "?"
        name = (q.get("name", [""])[0] or "").strip()[:16]
        dev = (q.get("dev", [""])[0] or "").strip() or "Linux"
        try: best = max(0, int(float(q.get("best", ["0"])[0])))
        except Exception: best = 0
        with LOCK:
            data = load()
            for k in list(data):
                if is_local(k, str(data[k].get("dev", ""))): del data[k]
            v = data.get(ip, {})
            entry = {"name": name or str(v.get("name") or ""), "dev": dev,
                     "best": max(int(v.get("best", 0) or 0), best), "last_seen": time.time()}
            if not is_local(ip, dev):
                data[ip] = entry
                save(data)
        rows = []
        for k, v in sorted(data.items()):
            seen = float(v.get("last_seen", 0))
            rows.append({"ip": k, "name": str(v.get("name") or ""), "dev": str(v.get("dev", "?")),
                         "best": int(v.get("best", 0) or 0), "on": time.time() - seen <= 8, "last_seen": seen})
        rows.sort(key=lambda r: (-r["best"], r["ip"]))
        self.send(json.dumps({"myip": ip, "online": sum(1 for r in rows if r["on"]),
                              "best": max([r["best"] for r in rows], default=0), "players": rows},
                             ensure_ascii=False), "application/json")

HTML = r"""<!doctype html>
<html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,user-scalable=no">
<title>Cat Tank v3</title>
<style>
*{box-sizing:border-box}body{margin:0;padding:14px;background:#0f1115;color:#e6e9ef;font-family:system-ui,"Segoe UI",Arial,sans-serif}.wrap{max-width:600px;margin:0 auto}.bar{display:flex;flex-wrap:wrap;gap:8px 12px;align-items:center;background:#1b1e25;border-radius:12px;padding:10px 12px;font-size:14px}.bar b{color:#9aa3b2}#nick{background:#232733;color:#fff;border:1px solid #333a48;border-radius:8px;padding:6px 8px;width:150px;outline:none}canvas{display:block;width:100%;max-width:600px;height:auto;background:#181a1f;border-radius:12px;margin-top:10px}.pad{display:flex;gap:8px;margin-top:10px}.pad button{flex:1;font-size:24px;padding:14px 0;background:#232733;color:#e6e9ef;border:1px solid #333a48;border-radius:10px;touch-action:none;user-select:none;-webkit-user-select:none}.pad button[data-dir="restart"]{font-size:15px;color:#f2d024}#plist{margin-top:12px;background:#1b1e25;border-radius:12px;padding:10px 12px;font-size:13px;line-height:1.8;word-break:break-all}
</style></head>
<body><div class="wrap">
<div class="bar"><span><b>Уровень:</b> <span id="lvl">1</span></span><span><b>Время:</b> <span id="sec">0</span> с</span><span><b>Рекорд:</b> <span id="best">0</span> с</span><span><b>Онлайн:</b> <span id="online">0</span></span><span><b>Вы:</b> <input id="nick" placeholder="Твоё имя" maxlength="16"></span></div>
<canvas id="cv" width="600" height="360"></canvas>
<div class="pad"><button data-dir="restart">&#8635;</button><button data-dir="up">&#9650;</button><button data-dir="left">&#9668;</button><button data-dir="right">&#9658;</button><button data-dir="down">&#9660;</button></div>
<div id="plist"></div></div>
<script>
const cv=document.getElementById("cv"),ctx=cv.getContext("2d"),W=600,H=360,el=id=>document.getElementById(id);
const nick=el("nick"),list=el("plist");
let startTime,lastTime,sec,lvl,best=0,over=false,cat,tank,bullets,nextShot,note="",noteUntil=0;
const held={up:0,down:0,left:0,right:0};

function reset(){startTime=performance.now();lastTime=startTime;sec=0;lvl=1;over=false;
 cat={x:150,y:H/2,r:14};tank={y:H/2,d:1};bullets=[];nextShot=0;note="";held.up=held.down=held.left=held.right=0;}

function drawCat(){const c=cat,x=c.x,y=c.y,r=c.r;ctx.save();ctx.translate(x,y);
 ctx.fillStyle="#f0b429";                                   // уши
 ctx.beginPath();ctx.moveTo(-r*0.75,-r*0.30);ctx.lineTo(-r*0.98,-r*1.25);ctx.lineTo(-r*0.15,-r*0.80);ctx.closePath();ctx.fill();
 ctx.beginPath();ctx.moveTo(r*0.75,-r*0.30);ctx.lineTo(r*0.98,-r*1.25);ctx.lineTo(r*0.15,-r*0.80);ctx.closePath();ctx.fill();
 ctx.beginPath();ctx.arc(0,0,r,0,7);ctx.fill();              // морда
 ctx.fillStyle="#e8a63c";                                    // внутренности ушей
 ctx.beginPath();ctx.moveTo(-r*0.72,-r*0.45);ctx.lineTo(-r*0.86,-r*1.05);ctx.lineTo(-r*0.30,-r*0.72);ctx.closePath();ctx.fill();
 ctx.beginPath();ctx.moveTo(r*0.72,-r*0.45);ctx.lineTo(r*0.86,-r*1.05);ctx.lineTo(r*0.30,-r*0.72);ctx.closePath();ctx.fill();
 ctx.strokeStyle="#c98d2a";ctx.lineWidth=1.4;                // усы
 [-1,1].forEach(s=>{ctx.beginPath();ctx.moveTo(s*r*0.55,r*0.20);ctx.lineTo(s*r*1.35,r*0.05);ctx.stroke();});
 ctx.fillStyle="#2b2b33";                                    // глаза
 ctx.beginPath();ctx.arc(-r*0.40,-r*0.18,r*0.17,0,7);ctx.fill();
 ctx.beginPath();ctx.arc(r*0.40,-r*0.18,r*0.17,0,7);ctx.fill();
 ctx.fillStyle="#e8836b";                                    // нос
 ctx.beginPath();ctx.moveTo(-r*0.15,r*0.12);ctx.lineTo(r*0.15,r*0.12);ctx.lineTo(0,r*0.42);ctx.closePath();ctx.fill();
 ctx.restore();}

function drawTank(){const y=tank.y;ctx.save();ctx.translate(W-40,y);
 ctx.fillStyle="#3a4150";ctx.fillRect(-20,16,40,12);          // гусеница
 ctx.fillStyle="#8b93a3";[-11,0,11].forEach(dx=>{ctx.beginPath();ctx.arc(dx,22,4.5,0,7);ctx.fill();});
 ctx.fillStyle="#c8323c";ctx.fillRect(-16,-14,32,30);          // корпус
 ctx.fillStyle="#a02b36";ctx.fillRect(-16,-14,32,6);
 ctx.beginPath();ctx.arc(0,-14,9,Math.PI,0);ctx.fill();         // башня-круг
 ctx.fillStyle="#c8323c";ctx.fillRect(-32,-17,26,7);             // ствол
 ctx.fillStyle="#e05a66";ctx.beginPath();ctx.arc(0,-14,4,0,7);ctx.fill();
 ctx.restore();}

function draw(){ctx.clearRect(0,0,W,H);drawTank();
 ctx.fillStyle="#f2d024";bullets.forEach(b=>{ctx.fillRect(b.x-9,b.y-3,18,6);ctx.beginPath();ctx.arc(b.x-9,b.y,3,0,7);ctx.fill();});
 drawCat();
 if(note&&performance.now()<=noteUntil){ctx.fillStyle="#f2d024";ctx.font="bold 16px system-ui";ctx.textAlign="center";ctx.fillText(note,W/2,34);}
 if(over){ctx.fillStyle="rgba(0,0,0,.55)";ctx.fillRect(0,0,W,H);ctx.fillStyle="#fff";ctx.font="bold 30px system-ui";ctx.textAlign="center";ctx.fillText("Игра окончена",W/2,H/2-6);ctx.font="14px system-ui";ctx.fillStyle="#9aa3b2";ctx.fillText("Рекорд: "+best+" с — нажми Рестарт",W/2,H/2+22);}
}

function frame(now){const dt=Math.min((now-lastTime)/1000,0.05);lastTime=now;
 sec=Math.floor((performance.now()-startTime)/1000);
 if(!over){const nl=Math.floor(sec/10)+1,s=(320+(nl-1)*55)*dt,bSpeed=400+(nl-1)*60,gap=Math.max(350,1500-(nl-1)*200);
  if(nl!==lvl){lvl=nl;note="Уровень "+lvl;noteUntil=performance.now()+1600;}
  cat.r=14+Math.floor(sec/5);
  if(held.up)cat.y-=s;if(held.down)cat.y+=s;if(held.left)cat.x-=s;if(held.right)cat.x+=s;
  cat.x=Math.max(cat.r,Math.min(W-56-cat.r,cat.x));            // не прячется за танком
  cat.y=Math.max(cat.r,Math.min(H-cat.r,cat.y));
  if(cat.y<20||cat.y>H-20)tank.d=cat.y<tank.y?-1:1;             // кот у края — танк наводится и добивает
  tank.y+=tank.d*160*dt;if(tank.y<20){tank.y=20;tank.d=1;}if(tank.y>H-20){tank.y=H-20;tank.d=-1;}
  if(now>=nextShot){bullets.push({x:W-72,y:tank.y,v:bSpeed});nextShot=now+gap;}
  bullets.forEach(b=>b.x-=b.v*dt);bullets=bullets.filter(b=>b.x>-24);
  for(const b of bullets)if(Math.hypot(b.x-cat.x,b.y-cat.y)<cat.r+5){over=true;break;}
  if(sec>best)best=sec;
 }draw();el("lvl").textContent=lvl;el("sec").textContent=sec;el("best").textContent=best;
 requestAnimationFrame(frame);}

function devTag(){const ua=navigator.userAgent,os=/Android/.test(ua)?"Android":/iPhone|iPad/.test(ua)?"iOS":/Windows/.test(ua)?"Win32":"Linux";return os+" · "+window.innerWidth+"x"+window.innerHeight;}
function when(ts){const t=new Date(ts*1000),p=n=>String(n).padStart(2,"0");return p(t.getDate())+"."+p(t.getMonth()+1)+" "+p(t.getHours())+":"+p(t.getMinutes());}
function render(d){el("online").textContent=d.online;if(d.best>best)best=d.best;
 list.innerHTML=(d.players||[]).map(p=>{const st=p.on?"🟢":"🔴",nm=p.name?p.name+" ":"";return "<div>"+st+" "+(p.name?nm+"["+p.ip+"]":p.ip)+" ("+p.dev+") — рекорд: "+p.best+" с"+(p.on?"":" (был "+when(p.last_seen)+")")+"</div>";}).join("")||"<div>Пока пусто</div>";}
function ping(){fetch("/api/ping?best="+best+"&name="+encodeURIComponent(nick.value.trim())+"&dev="+encodeURIComponent(devTag()),{cache:"no-store"}).then(r=>r.json()).then(render).catch(()=>{});}

addEventListener("keydown",e=>{const k=e.key;if(k.indexOf("Arrow")===0){held[k.slice(5).toLowerCase()]=1;e.preventDefault();}else if(k===" "||k==="r"||k==="R")reset();});
addEventListener("keyup",e=>{const k=e.key;if(k.indexOf("Arrow")===0)held[k.slice(5).toLowerCase()]=0;});
document.querySelectorAll(".pad button").forEach(b=>{const d=b.dataset.dir;b.addEventListener("pointerdown",()=>d==="restart"?reset():held[d]=1);["pointerup","pointercancel"].forEach(ev=>b.addEventListener(ev,()=>held[d]=0));});
addEventListener("blur",()=>{held.up=held.down=held.left=held.right=0;});
nick.value=localStorage.getItem("ct3_nick")||"";
nick.addEventListener("input",()=>localStorage.setItem("ct3_nick",nick.value.trim()));
reset();ping();setInterval(ping,5000);requestAnimationFrame(frame);
</script></body></html>"""

if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
