import webbrowser
from http.server import HTTPServer, BaseHTTPRequestHandler

HTML = r"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<title>Calculator</title>
<style>
*{box-sizing:border-box}
body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;background:#14161c;font-family:"Segoe UI",Arial,sans-serif}
.card{width:320px;padding:18px;border-radius:14px;background:#1e2128;box-shadow:0 10px 30px rgba(0,0,0,.45)}
#out{background:#0f1116;color:#e8ecf3;text-align:right;font-size:28px;padding:14px;border-radius:10px;margin-bottom:14px;min-height:56px}
.keys{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}
button{border:0;background:#2b3038;color:#e8ecf3;font-size:18px;padding:14px;border-radius:9px;cursor:pointer}
button:hover{background:#363c47}
button.eq{background:#3d7cf3}
.wide{grid-column:span 2}
</style>
</head>
<body>
<div class="card">
<div id="out">0</div>
<div class="keys">
<button onclick="calc('C')">C</button><button onclick="calc('<=')">&#9003;</button><button onclick="calc('/')">&#247;</button><button onclick="calc('*')">&#215;</button>
<button onclick="calc('7')">7</button><button onclick="calc('8')">8</button><button onclick="calc('9')">9</button><button onclick="calc('-')">-</button>
<button onclick="calc('4')">4</button><button onclick="calc('5')">5</button><button onclick="calc('6')">6</button><button onclick="calc('+')">+</button>
<button onclick="calc('1')">1</button><button onclick="calc('2')">2</button><button onclick="calc('3')">3</button><button class="eq" onclick="calc('=')">=</button>
<button class="wide" onclick="calc('0')">0</button><button class="wide" onclick="calc('.')">.</button>
</div>
</div>
<script>
var s = "0", eq = false;
function calc(k) {
  var out = document.getElementById("out");
  if (k === "C") { s = "0"; }
  else if (k === "<=") { if (eq || s.length < 2) { s = "0"; } else { s = s.slice(0, -1); } }
  else if (k === "=") {
    var e = s.replace(/[+\-*\/]+$/, "");
    try {
      var r = Function("return (" + e + ")")();
      s = isFinite(r) ? String(Math.round(r * 1e12) / 1e12) : "Error";
    } catch (x) { s = "Error"; }
  } else if (k === ".") {
    var t = s.match(/[+\-*\/]*$/)[0];
    if (eq) { s = "0."; }
    else if (t.indexOf(".") < 0) { s += t === "" ? "0." : "."; }
  } else if ("+-*/".indexOf(k) >= 0 && k.length === 1) {
    var last = s.slice(-1);
    if ("+-*/".indexOf(last) >= 0 && last.length === 1) { s = s.slice(0, -1) + k; } else { s += k; }
  } else {
    if (eq || s === "0" || /[+\-*\/]$/.test(s)) { s = k; } else { s += k; }
  }
  eq = (k === "=");
  out.textContent = s.replace(/\*/g, "\u00d7").replace(/\//g, "\u00f7");
}
</script>
</body>
</html>"""


class H(BaseHTTPRequestHandler):
    def do_GET(self):
        b = HTML.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def log_message(self, fmt, *args):
        pass


if __name__ == "__main__":
    srv = HTTPServer(("127.0.0.1", 8034), H)
    webbrowser.open("http://127.0.0.1:8034")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
