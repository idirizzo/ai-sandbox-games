import http.server
import threading
import webbrowser

HTML = r"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<title>Test project verification</title>
<style>
*{box-sizing:border-box;margin:0}
body{min-height:100vh;display:flex;align-items:center;justify-content:center;background:#14161a;color:#e9e9ec;font-family:"Segoe UI",system-ui,sans-serif}
.calc{width:320px;padding:18px;border-radius:16px;background:#1d2025;box-shadow:0 14px 40px rgba(0,0,0,.5)}
#out{height:60px;display:flex;align-items:center;justify-content:flex-end;font-size:30px;overflow:hidden;white-space:nowrap}
.keys{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin-top:12px}
button{height:52px;border:0;border-radius:10px;background:#2a2f36;color:#e9e9ec;font-size:19px;cursor:pointer}
button:hover{background:#343a42}
button[data-key="C"]{background:#3d2c2c}
button[data-key="="]{background:#2f5d4f}
button[data-key="0"]{grid-column:span 4}
</style>
</head>
<body>
<div class="calc">
<div id="out">0</div>
<div class="keys">
<button data-key="C">C</button><button data-key=".">.</button><button data-key="/">/</button><button data-key="*">*</button>
<button data-key="7">7</button><button data-key="8">8</button><button data-key="9">9</button><button data-key="-">-</button>
<button data-key="4">4</button><button data-key="5">5</button><button data-key="6">6</button><button data-key="+">+</button>
<button data-key="1">1</button><button data-key="2">2</button><button data-key="3">3</button><button data-key="=">=</button>
<button data-key="0">0</button>
</div>
</div>
<script>
var out=document.getElementById('out'),expr='0';
function show(t){out.textContent=t}
document.querySelectorAll('[data-key]').forEach(function(b){
b.addEventListener('click',function(){
var k=b.getAttribute('data-key');
if(k==='C'){expr='0';show(expr);return}
if(k==='='){
if(!/^[0-9+\-*/.() ]+$/.test(expr)){expr='0';show('Error');return}
try{expr=String(Function('"use strict"; return ('+expr+')')())}catch(e){expr='0';show('Error');return}
show(expr)
}else{expr+=k;show(expr)}
})
})
</script>
</body>
</html>
"""


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(HTML.encode())

    def log_message(self, *args):
        pass


if __name__ == '__main__':
    server = http.server.ThreadingHTTPServer(("0.0.0.0", 8080), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    webbrowser.open('http://127.0.0.1:8080')
