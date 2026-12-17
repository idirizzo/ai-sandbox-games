import http.server
import threading
import webbrowser

PORT = 8080

HTML = r"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>qwen_calc</title>
<style>
*{box-sizing:border-box}
body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;
     background:#12141c;color:#e8ecf5;font-family:"Segoe UI",system-ui,sans-serif}
.calc{width:min(94vw,360px);padding:18px;border-radius:18px;background:#1b1e2a;
      box-shadow:0 10px 30px rgba(0,0,0,.35)}
.disp{background:#0d0f16;border-radius:12px;padding:14px 16px;text-align:right;
      font-size:34px;font-weight:600;min-height:64px;line-height:38px;
      white-space:nowrap;overflow:hidden}
.hint{margin-top:10px;font-size:12px;color:#7b8398;text-align:center}
.keys{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-top:14px}
button{border:0;border-radius:12px;background:#2a2f3d;color:#e8ecf5;font-size:20px;
       height:56px;cursor:pointer}
button:hover{background:#353b4c}
button:active{transform:translateY(1px)}
.wide{grid-column:span 2;background:#2f3a4d}
.op{background:#26304a;color:#8fb8ff}
.eq{background:#3b6df5;color:#fff}
@media (max-width:480px){
  .disp{font-size:30px;min-height:56px;line-height:32px}
  button{height:64px;font-size:22px}
}
</style>
</head>
<body>
<div class="calc">
  <div class="disp" id="disp">0</div>
  <div class="keys">
    <button data-k="clear" class="wide">C</button>
    <button data-k="bs" class="wide">&#9003;</button>
    <button data-k="7">7</button>
    <button data-k="8">8</button>
    <button data-k="9">9</button>
    <button data-k="op" data-op="/" class="op">&#247;</button>
    <button data-k="4">4</button>
    <button data-k="5">5</button>
    <button data-k="6">6</button>
    <button data-k="op" data-op="*" class="op">&#215;</button>
    <button data-k="1">1</button>
    <button data-k="2">2</button>
    <button data-k="3">3</button>
    <button data-k="op" data-op="-" class="op">&#8722;</button>
    <button data-k="0">0</button>
    <button data-k="dot">.</button>
    <button data-k="eq" class="eq">=</button>
    <button data-k="op" data-op="+" class="op">+</button>
  </div>
  <div class="hint">Клавиши ПК: 0-9 . Enter Backspace Esc</div>
</div>
<script>
var a = "", op = null, b = "", err = false;
var MAP = {"/": "\u00F7", "*": "\u00D7", "-": "\u2212", "+": "+"};

function calc(){
  var x = parseFloat(a), y = (b === "") ? 0 : parseFloat(b);
  if(op === "/"){ return (y === 0) ? null : x / y; }
  if(op === "*"){ return x * y; }
  if(op === "-"){ return x - y; }
  return x + y;
}

function fmt(n){
  var s = String(n);
  return (s.length > 14) ? String(Number(n.toPrecision(12))) : s;
}

function digit(d){
  if(op === null){ a = (a === "") ? d : a + d; }
  else { b = (b === "") ? d : b + d; }
}

function dot(){
  if(op === null){
    if(a === ""){ a = "0"; }
    if(a.indexOf(".") < 0){ a += "."; }
  } else {
    if(b === ""){ b = "0"; }
    if(b.indexOf(".") < 0){ b += "."; }
  }
}

function opSet(o){
  if(op === null){ if(a !== ""){ op = o; } }
  else if(b !== ""){
    var r = calc();
    if(r === null){ err = true; return; }
    a = fmt(r); b = ""; op = o;
  } else { op = o; }
}

function eq(){
  if(op === null || a === ""){ return; }
  var r = calc();
  if(r === null){ err = true; return; }
  a = fmt(r); op = null; b = "";
}

function back(){
  if(op === null){ a = a.slice(0, -1); } else { b = b.slice(0, -1); }
}

function clearAll(){ a = ""; op = null; b = ""; err = false; }

function handle(k, o){
  if(err){ err = false; }
  if(k === "clear"){ clearAll(); }
  else if(k === "bs"){ back(); }
  else if(k === "dot"){ dot(); }
  else if(k === "eq"){ eq(); }
  else if(k === "op"){ opSet(o); }
  else { digit(k); }
  render();
}

function render(){
  var t;
  if(err){ t = "\u001E\u0438\u0448\u0438\u0431\u0440\u0430"; }
  else {
    t = a + (op ? MAP[op] : "") + (b || "");
    if(t === ""){ t = "0"; }
  }
  document.getElementById("disp").textContent = t;
}

document.querySelectorAll("[data-k]").forEach(function(btn){
  btn.addEventListener("click", function(){
    handle(btn.getAttribute("data-k"), btn.getAttribute("data-op"));
  });
});

window.addEventListener("keydown", function(e){
  var k = e.key;
  if(/^[0-9]$/.test(k)){ handle(k); }
  else if(k === "."){ handle("dot"); }
  else if(k === "Enter"){ e.preventDefault(); handle("eq"); }
  else if(k === "Backspace"){ e.preventDefault(); handle("bs"); }
  else if(k === "Escape" || k === "c" || k === "C"){ handle("clear"); }
  else if(k === "+" || k === "-" || k === "*" || k === "/"){ e.preventDefault(); handle("op", k); }
});

render();
</script>
</body>
</html>"""


class Handler(http.server.BaseHTTPRequestHandler):

    def do_GET(self):
        body = HTML.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        pass


def main():
    threading.Timer(0.4, lambda: webbrowser.open("http://127.0.0.1:8080")).start()
    server = http.server.ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
