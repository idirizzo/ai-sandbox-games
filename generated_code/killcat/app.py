import http.server
import os
import threading
import webbrowser

PORT = int(os.getenv("PORT", "8080"))
ThreadingHTTPServer = http.server.ThreadingHTTPServer

HTML = r"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>killcat</title>
<style>
  * { box-sizing: border-box; }
  body {
    margin: 0; min-height: 100vh; padding: 24px;
    display: flex; flex-direction: column; align-items: center; gap: 16px;
    background: #0e1219; color: #c9d7ee;
    font-family: Consolas, "Lucida Console", monospace;
  }
  h1 { margin: 0; font-size: 20px; letter-spacing: 4px; color: #ffd166; }
  .bar { display: flex; align-items: center; gap: 10px; }
  button {
    padding: 8px 16px; border: 1px solid #2a3547; border-radius: 6px;
    background: #1b2230; color: #c9d7ee; cursor: pointer;
    font-family: inherit; font-size: 13px; letter-spacing: 1px;
  }
  button:hover { background: #24304a; border-color: #3a4a63; }
  .hint { font-size: 12px; color: #6b7a90; }
  canvas {
    display: block; border: 1px solid #2a3547; border-radius: 8px;
    background: #171c28; cursor: crosshair; max-width: 100%;
  }
</style>
</head>
<body>
<h1>CAT SHOOTER</h1>
<div class="bar">
  <button data-act="restart">RESTART</button>
  <button data-act="pause">PAUSE</button>
  <span class="hint">mouse &mdash; aim, click &mdash; fire</span>
</div>
<canvas id="game" width="960" height="540"></canvas>
<script>
(function () {
  "use strict";

  var cv = document.getElementById("game");
  var ctx = cv.getContext("2d");
  var W = cv.width, H = cv.height;
  var GROUND = H - 90;
  var TAU = Math.PI * 2;
  var PIV = { x: W / 2, y: GROUND - 18 };

  // ---------- state ----------
  var cats = [];
  var shells = [];
  var flashes = [];
  var score = 0;
  var best = Number(localStorage.getItem("cats.best") || "0");
  var state = "play";            // play | pause | over
  var spawnT = 1.2;
  var lastShot = performance.now();
  var aim = { x: W / 2, y: GROUND - 200 };
  var tank = { x: W / 2, angle: -Math.PI / 4 };

  // ---------- helpers ----------
  function rr(x, y, w, h, r) {
    ctx.beginPath();
    ctx.moveTo(x + r, y);
    ctx.arcTo(x + w, y, x + w, y + h, r);
    ctx.arcTo(x + w, y + h, x, y + h, r);
    ctx.arcTo(x, y + h, x, y, r);
    ctx.arcTo(x, y, x + w, y, r);
    ctx.closePath();
  }

  function syncUI() {
    var b = document.querySelector('[data-act="pause"]');
    if (b) b.textContent = state === "pause" ? "RESUME" : "PAUSE";
  }

  // ---------- input ----------
  cv.addEventListener("mousemove", function (e) {
    var r = cv.getBoundingClientRect();
    aim.x = (e.clientX - r.left) * (W / r.width);
    aim.y = (e.clientY - r.top) * (H / r.height);
  });

  cv.addEventListener("click", fire);

  document.querySelectorAll("[data-act]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var act = btn.getAttribute("data-act");
      if (act === "restart") reset();
      else if (act === "pause" && state !== "over") {
        state = state === "play" ? "pause" : "play";
        syncUI();
      }
    });
  });

  // ---------- logic ----------
  function fire() {
    if (state !== "play") return;
    var now = performance.now();
    if (now - lastShot < 350) return;
    lastShot = now;
    var ax = aim.x, ay = Math.min(aim.y, GROUND - 46);
    var a = Math.atan2(ay - PIV.y, ax - PIV.x);
    shells.push({
      x: PIV.x + Math.cos(a) * 46, y: PIV.y + Math.sin(a) * 46,
      vx: Math.cos(a) * 700, vy: Math.sin(a) * 700
    });
  }

  function spawnCat() {
    var dir = Math.random() < 0.5 ? 1 : -1;
    cats.push({
      x: dir === 1 ? -30 : W + 30,
      y: GROUND - 18,
      dir: dir,
      speed: Math.min(260, 95 + score * 1.5) + Math.random() * 25,
      phase: Math.random() * 6
    });
  }

  function gameOver() {
    state = "over";
    best = Math.max(best, score);
    localStorage.setItem("cats.best", String(best));
    syncUI();
  }

  function reset() {
    best = Math.max(best, score);
    localStorage.setItem("cats.best", String(best));
    cats.length = shells.length = flashes.length = 0;
    score = 0; spawnT = 1.2; state = "play";
    lastShot = performance.now();
    syncUI();
  }

  function update(dt) {
    var ay = Math.min(aim.y, GROUND - 46);
    tank.angle = Math.atan2(ay - PIV.y, aim.x - PIV.x);

    spawnT -= dt;
    if (spawnT <= 0) {
      spawnCat();
      spawnT = Math.max(0.4, 1.5 - score * 0.01);
    }

    for (var i = cats.length - 1; i >= 0; i--) {
      var c = cats[i];
      c.x += c.dir * c.speed * dt;
      c.phase += dt;
      if (Math.abs(c.x - tank.x) < 30) { gameOver(); break; }
    }

    for (var k = shells.length - 1; k >= 0; k--) {
      var s = shells[k];
      s.x += s.vx * dt;
      s.y += s.vy * dt;
      var hit = false;
      for (var j = cats.length - 1; j >= 0 && !hit; j--) {
        var t = cats[j];
        var dx = s.x - t.x, dy = s.y - t.y;
        if (dx > -26 && dx < 34 && dy > -28 && dy < 16) {
          flashes.push({ x: t.x + dx * 0.5, y: t.y + dy * 0.5, t: 0 });
          cats.splice(j, 1);
          score++;
          hit = true;
        }
      }
      if (hit || s.x < -30 || s.x > W + 30 || s.y < -30 || s.y > H + 30) shells.splice(k, 1);
    }

    for (var m = flashes.length - 1; m >= 0; m--) {
      flashes[m].t += dt;
      if (flashes[m].t > 0.5) flashes.splice(m, 1);
    }
  }

  // ---------- drawing ----------
  function drawCat(c) {
    var w = Math.sin(c.phase * 9);
    ctx.save();
    ctx.translate(c.x, c.y);
    ctx.scale(c.dir, 1);
    ctx.fillStyle = "#d8863a";
    rr(-10 + w * 2, 8, 4, 12, 2); ctx.fill();
    rr(-2 - w * 2, 8, 4, 12, 2); ctx.fill();
    rr(6 + w * 2, 8, 4, 12, 2); ctx.fill();
    ctx.strokeStyle = "#d8863a";
    ctx.lineWidth = 3;
    ctx.lineCap = "round";
    ctx.beginPath();
    ctx.moveTo(-15, -2);
    ctx.quadraticCurveTo(-27, -4 + w * 3, -23, -14);
    ctx.stroke();
    ctx.fillStyle = "#f0a34b";
    ctx.beginPath(); ctx.ellipse(0, 0, 17, 12, 0, 0, TAU); ctx.fill();
    ctx.beginPath(); ctx.arc(15, -6, 10, 0, TAU); ctx.fill();
    ctx.beginPath(); ctx.moveTo(9, -13); ctx.lineTo(12, -22); ctx.lineTo(17, -14); ctx.closePath(); ctx.fill();
    ctx.beginPath(); ctx.moveTo(18, -14); ctx.lineTo(23, -21); ctx.lineTo(25, -11); ctx.closePath(); ctx.fill();
    ctx.fillStyle = "#1b2030";
    ctx.beginPath(); ctx.arc(20, -6, 2.2, 0, TAU); ctx.fill();
    ctx.restore();
  }

  function drawTank() {
    ctx.save();
    ctx.translate(tank.x, GROUND);
    ctx.fillStyle = "#39435a";
    rr(-28, -14, 56, 14, 6); ctx.fill();
    ctx.fillStyle = "#5f7ba6";
    rr(-24, -34, 48, 20, 6); ctx.fill();
    ctx.save();
    ctx.translate(0, PIV.y - GROUND);
    ctx.rotate(tank.angle);
    ctx.fillStyle = "#8fb0dd";
    rr(-2, -4, 46, 8, 3); ctx.fill();
    ctx.beginPath(); ctx.arc(0, 0, 11, 0, TAU); ctx.fill();
    ctx.restore();
    ctx.restore();
  }

  function drawShell(s) {
    ctx.save();
    ctx.shadowColor = "#ffd166";
    ctx.shadowBlur = 10;
    ctx.fillStyle = "#ffd166";
    ctx.beginPath(); ctx.arc(s.x, s.y, 6, 0, TAU); ctx.fill();
    ctx.restore();
  }

  function draw() {
    ctx.fillStyle = "#171c28";
    ctx.fillRect(0, 0, W, H);

    ctx.strokeStyle = "rgba(255,255,255,0.04)";
    ctx.lineWidth = 1;
    for (var x = 60; x < W; x += 60) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H); ctx.stroke(); }
    for (var y = 60; y < H; y += 60) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke(); }

    ctx.strokeStyle = "#2a3547";
    ctx.lineWidth = 2;
    ctx.beginPath(); ctx.moveTo(0, GROUND + 1); ctx.lineTo(W, GROUND + 1); ctx.stroke();

    for (var i = 0; i < flashes.length; i++) {
      var f = flashes[i];
      var p = Math.min(1, f.t / 0.5);
      ctx.save();
      ctx.globalAlpha = 1 - p;
      ctx.strokeStyle = "#ffd166";
      ctx.lineWidth = 3;
      ctx.beginPath(); ctx.arc(f.x, f.y, 8 + p * 42, 0, TAU); ctx.stroke();
      ctx.restore();
    }

    for (var n = 0; n < cats.length; n++) drawCat(cats[n]);
    drawTank();
    for (var m = 0; m < shells.length; m++) drawShell(shells[m]);

    ctx.font = "bold 15px Consolas, monospace";
    ctx.fillStyle = "#c9d7ee";
    ctx.textAlign = "left";
    ctx.fillText("SCORE " + score, 16, 28);
    ctx.textAlign = "right";
    ctx.fillText("CATS " + cats.length + "   BEST " + best, W - 16, 28);

    if (state === "pause") {
      ctx.textAlign = "center";
      ctx.fillStyle = "#ffd166";
      ctx.font = "bold 30px Consolas, monospace";
      ctx.fillText("PAUSED", W / 2, H / 2);
    }

    if (state === "over") {
      ctx.fillStyle = "rgba(10,13,20,0.75)";
      ctx.fillRect(0, 0, W, H);
      ctx.textAlign = "center";
      ctx.fillStyle = "#ffd166";
      ctx.font = "bold 40px Consolas, monospace";
      ctx.fillText("GAME OVER", W / 2, H / 2 - 10);
      ctx.font = "18px Consolas, monospace";
      ctx.fillStyle = "#c9d7ee";
      ctx.fillText("SCORE " + score + "   --   click RESTART", W / 2, H / 2 + 30);
    }
  }

  // ---------- frame driver (single) ----------
  var last = performance.now();
  function loop(now) {
    var dt = Math.min(0.05, (now - last) / 1000);
    last = now;
    if (state === "play") update(dt);
    draw();
    requestAnimationFrame(loop);
  }

  syncUI();
  requestAnimationFrame(loop);
})();
</script>
</body>
</html>
"""


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path in ("/", "/index.html"):
            body = HTML.encode("utf-8")
            ctype = "text/html; charset=utf-8"
        else:
            body = b"Not Found"
            ctype = "text/plain; charset=utf-8"
        self.send_response(200 if ctype.startswith("text/html") else 404)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        pass


def main():
    server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    if os.getenv("HEADLESS") != "1":
        threading.Timer(0.4, lambda: webbrowser.open("http://127.0.0.1:%d" % PORT)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
