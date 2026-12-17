import http.server
import threading
import webbrowser

HTML = r"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<title>fireball</title>
<style>
*{box-sizing:border-box;margin:0}
html,body{height:100%}
body{display:flex;flex-direction:column;background:#0d1017;color:#e8ecf4;font-family:"Segoe UI",system-ui,sans-serif}
.panel{display:flex;gap:14px;align-items:center;flex-wrap:wrap;padding:12px 16px;background:#1b2030;border-bottom:1px solid #2a3145}
button{padding:8px 16px;font-size:14px;color:#e8ecf4;background:#2c3a5c;border:1px solid #3d4d75;border-radius:8px;cursor:pointer}
button:hover{background:#37496f}
label{display:flex;align-items:center;gap:8px;font-size:14px;color:#aab4c8}
input[type=range]{width:160px}
.counter{font-size:14px;color:#aab4c8}
.counter b{color:#7fd4ff;font-weight:600}
canvas.field{flex:1;display:block;width:100%}
</style>
</head>
<body>

<div class="panel">
  <button id="toggleBtn" data-action="toggle">Пауза</button>
  <button data-action="reset">Сброс</button>
  <label>Скорость <input type="range" id="speedRange" min="1" max="20" step="1" value="" data-default="6"></label>
  <span class="counter">Толчки: <b id="bumpCount">0</b></span>
<span class="counter">Попадания: <b id="hitCount">0</b></span>
</div>

<canvas id="field" class="field"></canvas>

<script>
const canvas   = document.querySelector("#field");
const ctx      = canvas.getContext("2d");
const panel    = document.querySelector(".panel");
const speedRange = document.querySelector("#speedRange");
const toggleBtn  = document.querySelector("#toggleBtn");
const bumpCount  = document.querySelector("#bumpCount");
const hitCount   = document.querySelector("#hitCount");

const R = 18;          // радиус шарика
const MAX_SPEED = 9;   // предел скорости
const BASE = 6;        // базовая скорость слайдера
const BUMP_MS = 500;   // период случайного толчка

let ball = {x: 0, y: 0, vx: 0, vy: 0};
let running = true;
let bumps = 0;
let hits = 0;
let lastBump = 0;

function rand(a, b){ return a + Math.random() * (b - a); }

function clampSpeed(){
  const sp = Math.hypot(ball.vx, ball.vy);
  if (sp > MAX_SPEED){
    const k = MAX_SPEED / sp;
    ball.vx *= k; ball.vy *= k;
  } else if (sp < 1.5){
    const ang = rand(0, Math.PI * 2);
    ball.vx = Math.cos(ang) * 3;
    ball.vy = Math.sin(ang) * 3;
  }
}

function reset(){
  ball.x = rand(R, canvas.width - R);
  ball.y = rand(R, canvas.height - R);
  const ang = rand(0, Math.PI * 2), sp = rand(2.5, 4.5);
  ball.vx = Math.cos(ang) * sp;
  ball.vy = Math.sin(ang) * sp;
  bumps = 0;
  hits = 0;
  bumpCount.textContent = "0";
  hitCount.textContent = "0";
}

function bump(){
  ball.vx += rand(-3, 3);
  ball.vy += rand(-3, 3);
  clampSpeed();
  bumps++;
  bumpCount.textContent = String(bumps);
}

function step(mult){
  ball.x += ball.vx * mult;
  ball.y += ball.vy * mult;
  if (ball.x < R)     { ball.x = R;     ball.vx = Math.abs(ball.vx); }
  if (ball.x > canvas.width - R) { ball.x = canvas.width - R; ball.vx = -Math.abs(ball.vx); }
  if (ball.y < R)     { ball.y = R;     ball.vy = Math.abs(ball.vy); }
  if (ball.y > canvas.height - R){ ball.y = canvas.height - R; ball.vy = -Math.abs(ball.vy); }
}

function draw(){
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  const g = ctx.createRadialGradient(ball.x - 6, ball.y - 6, 2, ball.x, ball.y, R + 4);
  g.addColorStop(0, "#bfe9ff");
  g.addColorStop(0.5, "#3f8fd8");
  g.addColorStop(1, "#1d4e7a");
  ctx.beginPath();
  ctx.arc(ball.x, ball.y, R, 0, Math.PI * 2);
  ctx.fillStyle = g;
  ctx.fill();
}

function fit(){
  canvas.width  = canvas.clientWidth;
  canvas.height = window.innerHeight - panel.offsetHeight;
}

function loop(t){
  if (running){
    const mult = Number(speedRange.value) / BASE;
    step(mult);
    if (t - lastBump >= BUMP_MS){ bump(); lastBump = t; }
  }
  draw();
  requestAnimationFrame(loop);
}

const actions = {
  toggle(){
    running = !running;
    toggleBtn.textContent = running ? "Пауза" : "Пуск";
  },
  reset(){
    fit();
    reset();
    lastBump = performance.now();
  }
};

document.querySelectorAll("[data-action]").forEach(function(btn){
  btn.addEventListener("click", function(){ actions[btn.dataset.action](); });
});

canvas.addEventListener("pointerdown", function(e){
  const rect = canvas.getBoundingClientRect();
  const mx = e.clientX - rect.left;
  const my = e.clientY - rect.top;
  const dx = mx - ball.x, dy = my - ball.y;
  if (dx * dx + dy * dy <= R * R){
    hits++;
    hitCount.textContent = String(hits);
    const ang = rand(0, Math.PI * 2), sp = rand(4, MAX_SPEED);
    ball.vx = Math.cos(ang) * sp;
    ball.vy = Math.sin(ang) * sp;
  }
});

speedRange.value = speedRange.dataset.default;
window.addEventListener("resize", fit);

fit();
reset();
lastBump = performance.now();
requestAnimationFrame(loop);
</script>
</body>
</html>"""


class Handler(http.server.BaseHTTPRequestHandler):

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            body, ctype = HTML.encode("utf-8"), "text/html; charset=utf-8"
        else:
            body, ctype = b"Not found", "text/plain; charset=utf-8"
            self.send_response(404)
        self.send_response(200 if self.path in ("/", "/index.html") else 404)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        pass


def main():
    server = http.server.ThreadingHTTPServer(("0.0.0.0", 8080), Handler)
    threading.Timer(0.4, lambda: webbrowser.open("http://127.0.0.1:8080")).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
