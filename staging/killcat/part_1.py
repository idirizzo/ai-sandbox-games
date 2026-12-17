# 

---SEARCH---
# Проект: report
# Файл: app.py

import os, json, webbrowser, threading
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

PORT = int(os.getenv("PORT", "8080"))

HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Report</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:'Segoe UI',system-ui,sans-serif;background:#f4f6f9;color:#222;min-height:100vh;display:flex;flex-direction:column}
header{background:#1e293b;color:#fff;padding:16px 24px;font-size:20px;font-weight:700;text-align:center}
.container{max-width:820px;margin:0 auto;padding:24px;width:100%}
.card{background:#fff;border-radius:10px;box-shadow:0 2px 8px rgba(0,0,0,.07);padding:20px;margin-bottom:20px}
.card h2{font-size:16px;color:#475569;margin-bottom:12px;border-bottom:1px solid #e2e8f0;padding-bottom:8px}
label{display:block;font-size:13px;color:#64748b;margin:8px 0 2px}
input[type="text"],textarea,select{width:100%;padding:8px 10px;border:1px solid #cbd5e1;border-radius:6px;font-size:14px;background:#fff}
textarea{min-height:80px;resize:vertical}
.btn-row{display:flex;gap:10px;margin-top:14px;flex-wrap:wrap}
button{padding:8px 18px;border:none;border-radius:6px;font-size:14px;cursor:pointer;font-weight:600}
button.primary{background:#3b82f6;color:#fff}
button.secondary{background:#e2e8f0;color:#334155}
button.danger{background:#ef4444;color:#fff}
table{width:100%;border-collapse:collapse;margin-top:12px;font-size:14px}
th,td{text-align:left;padding:6px 10px;border-bottom:1px solid #e2e8f0}
th{background:#f1f5f9;color:#475569;font-weight:600}
tr:hover td{background:#f8fafc}
.status-bar{display:flex;justify-content:space-between;align-items:center;padding:10px 24px;background:#e2e8f0;font-size:13px;color:#475569}
.empty{text-align:center;color:#94a3b8;padding:32px;font-style:italic}
.tag{display:inline-block;background:#dbeafe;color:#1e40af;border-radius:4px;padding:2px 8px;font-size:12px;margin:2px}
</style>
</head>
<body>
<header>📊 Report Builder</header>
<div class="container">

<div class="card" id="form-card">
<h2>New Entry</h2>
<label>Title</label>
<input type="text" id="inp-title" placeholder="">
<label>Status</label>
<select id="inp-status"><option value="draft">Draft</option><option value="in-progress">In Progress</option><option value="done">Done</option></select>
<label>Tags (comma-separated)</label>
<input type="text" id="inp-tags" placeholder="">
<label>Description</label>
<textarea id="inp-desc" placeholder=""></textarea>
<div class="btn-row">
<button class="primary" data-action="add">Add Entry</button>
<button class="secondary" data-action="clear-form">Clear Form</button>
</div>
</div>

<div class="card">
<h2>Entries (<span id="entry-count">0</span>)</h2>
<div id="entries-area"></div>
</div>

</div>
<div class="status-bar"><span id="status-msg">Ready</span><span id="status-time"></span></div>

<script>
(function(){
var state={entries:[]};

function $(s){return document.querySelector(s)}
function $$(s){return document.querySelectorAll(s)}

function load(){
  fetch('/snapshot').then(r=>r.json()).then(d=>{state=d;render()});
}

function do_POST(action,extra){
  var body=Object.assign({action:action},extra||{});
  return fetch('/',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})
    .then(r=>r.json()).then(d=>{state=d;render()});
}

function render(){
  var area=$('#entries-area');
  var count=state.entries.length;
  $('#entry-count').textContent=count;
  if(!count){area.innerHTML='<div class="empty">No entries yet.</div>';return;}
  var html='<table><tr><th>Title</th><th>Status</th><th>Tags</th><th>Description</th><th></th></tr>';
  state.entries.forEach(function(e,i){
    var tags=(e.tags||[]).map(t=>'<span class="tag">'+esc(t)+'</span>').join('');
    html+='<tr data-idx="'+i+'"><td>'+esc(e.title)+'</td><td>'+esc(e.status)+'</td><td>'+tags+'</td><td>'+esc(e.desc)+'</td>'
      +'<td><button class="danger" data-action="del" data-idx="'+i+'">✕</button></td></tr>';
  });
  html+='</table>';
  area.innerHTML=html;

  var done=state.entries.filter(e=>e.status==='done').length;
  $('#status-msg').textContent=count?count+' entries, '+done+' done':'Ready';
}

function esc(s){var d=document.createElement('div');d.textContent=s;return d.innerHTML;}

document.addEventListener('click',function(ev){
  var btn=ev.target.closest('[data-action]');
  if(!btn)return;
  var a=btn.dataset.action;
  if(a==='add'){
    do_POST('add',{title:$('#inp-title').value,status:$('#inp-status').value,
      tags:$('#inp-tags').value.split(',').map(s=>s.trim()).filter(Boolean),desc:$('#inp-desc').value})
      .then(()=>{clearForm()});
  } else if(a==='del'){
    do_POST('delete',{idx:+btn.dataset.idx}).then(()=>{});
  } else if(a==='clear-form'){
    clearForm();
  }
});

function clearForm(){
  $('#inp-title').value='';$('#inp-tags').value='';$('#inp-desc').value='';$('#inp-status').value='draft';
}

$('#status-time').textContent=new Date().toLocaleTimeString();
load();
})();
</script>
</body>
</html>"""


class Handler(BaseHTTPRequestHandler):

    def log_message(self, fmt, *args):
        pass

    def do_GET(self):
        if self.path == "/snapshot":
            body = json.dumps(store).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            body = HTML.encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        data = json.loads(self.rfile.read(length)) if length else {}
        action = data.get("action", "")
        if action == "add":
            store["entries"].append({
                "title": data.get("title", ""),
                "status": data.get("status", "draft"),
                "tags": data.get("tags", []),
                "desc": data.get("desc", ""),
            })
        elif action == "delete":
            idx = int(data.get("idx", -1))
            if 0 <= idx < len(store["entries"]):
                store["entries"].pop(idx)
        body = json.dumps(store).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


store = {"entries": []}

if __name__ == "__main__":
    server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    if os.getenv("HEADLESS") != "1":
        threading.Thread(target=lambda: webbrowser.open("http://127.0.0.1:%d" % PORT)).start()
    print(f"Report on http://127.0.0.1:{PORT}")
    server.serve_forever()
# ---SEARCH---
