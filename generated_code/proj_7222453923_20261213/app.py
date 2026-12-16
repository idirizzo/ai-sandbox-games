data-action="reset">ЗАНОВО</button>
      <p class="hint">Клавиши: &uarr; вперёд, &darr; назад, &larr;/&rarr; поворот ствола, Space — выстрел (сразу закрывает ход), R — рестарт.</p>
    </aside>
  </main>
</div>
<script>
const COLS=16, ROWS=12, CELL=40, MAXHP=3;
const DIR=[[0,-1],[1,0],[0,1],[-1,0]];
const cv=document.getElementById('board'), ctx=cv.getContext('2d');
const statusEl=document.getElementById('status'), movesEl=document.getElementById('moves');
const cards=document.querySelectorAll('[data-player]');
const key=(x,y)=>x+'-'+y;

let walls=new Set(), tanks=[], turn=0, movesLeft=3, over=-1, flash=null;

function free(x,y){return x>=0&&y>=0&&x<COLS&&y<ROWS&&!walls.has(key(x,y));}
function taken(x,y){return tanks.some(t=>t.x===x&&t.y===y);}

function newGame(){
  walls=new Set();
  for(let i=0;i<26;i++){
    const x=Math.floor(Math.random()*(COLS/2)), y=Math.floor(Math.random()*ROWS);
    walls.add(key(x,y)); walls.add(key(COLS-1-x,y));
  }
  tanks=[{name:'RED',color:'#d94b4b',x:2,y:5,d:1,hp:MAXHP},
         {name:'GREEN',color:'#4bb07a',x:COLS-3,y:6,d:3,hp:MAXHP}];
  for(const t of tanks) walls.delete(key(t.x,t.y));
  turn=0; movesLeft=3; over=-1; flash=null;
  render();
}

function endTurn(){turn=1-turn; movesLeft=3;}

function shoot(t){
  const d=DIR[t.d]; let x=t.x+d[0], y=t.y+d[1];
  while(x>=0&&y>=0&&x<COLS&&y<ROWS){
    if(walls.has(key(x,y))){flash={x:x,y:y,t:performance.now()};return;}
    const hit=tanks.find(o=>o!==t&&o.x===x&&o.y===y);
    if(hit){hit.hp--; flash={x:x,y:y,t:performance.now()}; if(hit.hp<=0) over=tanks.indexOf(hit); return;}
    x+=d[0]; y+=d[1];
  }
}

function act(a){
  if(over>=0){if(a==='reset')newGame();return;}
  const t=tanks[turn];
  if(a==='rotL'){t.d=(t.d+3)%4;movesLeft--;}
  else if(a==='rotR'){t.d=(t.d+1)%4;movesLeft--;}
  else if(a==='fwd'||a==='back'){
    const d=DIR[(t.d+(a==='fwd'?1:3))%4], nx=t.x+d[0], ny=t.y+d[1];
    if(free(nx,ny)&&!taken(nx,ny)){t.x=nx;t.y=ny;movesLeft--;}
  } else if(a==='fire'){shoot(t);endTurn();render();return;}
  else if(a==='skip'){endTurn();render();return;}
  else return;
  if(movesLeft<=0) endTurn();
  render();
}

function draw(){
  ctx.fillStyle='#141920';ctx.fillRect(0,0,cv.width,cv.height);
  ctx.strokeStyle='rgba(255,255,255,.05)';ctx.lineWidth=1;
  for(let x=1;x<COLS;x++){ctx.beginPath();ctx.moveTo(x*CELL+.5,0);ctx.lineTo(x*CELL+.5,cv.height);ctx.stroke();}
  for(let y=1;y<ROWS;y++){ctx.beginPath();ctx.moveTo(0,y*CELL+.5);ctx.lineTo(cv.width,y*CELL+.5);ctx.stroke();}
  walls.forEach(w=>{
    const p=w.split('-'), x=+p[0]*CELL, y=+p[1]*CELL;
    ctx.fillStyle='#2b3542';ctx.fillRect(x+3,y+3,CELL-6,CELL-6);
    ctx.strokeStyle='#3a4757';ctx.strokeRect(x+3.5,y+3.5,CELL-7,CELL-7);
  });
  tanks.forEach(t=>{
    const cx=t.x*CELL+CELL/2, cy=t.y*CELL+CELL/2;
    ctx.save();ctx.translate(cx,cy);ctx.rotate(t.d*Math.PI/2);
    ctx.fillStyle='#1b222c';ctx.strokeStyle=t.color;ctx.lineWidth=2;
    ctx.beginPath();ctx.roundRect(-13,-13,26,26,5);ctx.fill();ctx.stroke();
    ctx.lineWidth=4;ctx.beginPath();ctx.moveTo(0,-4);ctx.lineTo(0,-CELL/2+5);ctx.stroke();
    ctx.restore();
    ctx.fillStyle='#232b36';ctx.fillRect(cx-16,cy+18,32,4);
    ctx.fillStyle=t.color;ctx.fillRect(cx-16,cy+18,(t.hp/MAXHP)*32,4);
  });
  if(flash){
    const dt=(performance.now()-flash.t)/500;
    if(dt<1){
      ctx.globalAlpha=1-dt;ctx.fillStyle='#ffd166';
      ctx.beginPath();ctx.arc(flash.x*CELL+CELL/2,flash.y*CELL+CELL/2,7+dt*13,0,Math.PI*2);ctx.fill();
      ctx.globalAlpha=1;
    }
  }
}

function render(){
  statusEl.textContent = over>=0 ? tanks[over].name+' WINS' : tanks[turn].name+' — ваш ход';
  movesEl.textContent = over>=0 ? '0' : String(movesLeft);
  cards.forEach((c,i)=>{
    c.classList.toggle('on', over<0 && i===turn);
    c.querySelector('[data-hp="'+i+'"]').textContent=String(tanks[i].hp);
    c.querySelector('[data-fill="'+i+'"]').style.width=(tanks[i].hp/MAXHP*100)+'%';
  });
}

document.querySelectorAll('[data-action]').forEach(b=>b.addEventListener('click',()=>act(b.dataset.action)));

const KEYS={ArrowUp:'fwd',ArrowDown:'back',ArrowLeft:'rotL',ArrowRight:'rotR',' ':'fire'};
window.addEventListener('keydown',e=>{
  if(e.key==='r'||e.key==='R'){if(over>=0)newGame();return;}
  const a=KEYS[e.key];
  if(a){e.preventDefault();act(a);}
});

(function loop(){draw();requestAnimationFrame(loop);})();
newGame();
</script>
</body>
</html>
"""


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path in ("/", "/index.html"):
            body = HTML.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, fmt, *args):
        pass


def main():
    server = http.server.ThreadingHTTPServer(("0.0.0.0", 8080), Handler)
    threading.Timer(0.4, lambda: webbrowser.open("http://127.0.0.1:8080")).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.shutdown()


if __name__ == "__main__":
    main()
