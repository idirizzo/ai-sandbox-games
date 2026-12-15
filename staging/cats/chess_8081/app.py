"""Chess 8081 - шахматы без сервера логики. Порт 8081."""
import http.server, threading, webbrowser

PORT = 8081

HTML = r"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<title>Chess 8081</title>
<style>
*{box-sizing:border-box}
body{margin:0;min-height:100vh;display:flex;flex-direction:column;align-items:center;background:#141621;color:#e8e8f0;font-family:Consolas,"Courier New",monospace}
h1{margin:16px 0 8px;font-size:22px;letter-spacing:2px}
.bar{display:flex;gap:10px;align-items:center;margin-bottom:12px;flex-wrap:wrap}
button{font-family:inherit;font-size:14px;padding:6px 10px;border-radius:6px;border:1px solid #3a3f5c;background:#1e2233;color:#e8e8f0;cursor:pointer}
button:hover{background:#2b3150}
#status{font-size:14px;color:#9aa0bd}
#board{display:grid;grid-template-columns:repeat(8,64px);grid-auto-rows:64px;border:2px solid #3a3f5c;border-radius:8px;overflow:hidden}
.sq{position:relative;display:flex;align-items:center;justify-content:center;font-size:40px;line-height:1;cursor:pointer;user-select:none}
.sq.light{background:#b7a788}.sq.dark{background:#6d5b43}
.sq.sel{outline:3px solid #f2c14e inset}
.sq.chk{background:#8c3b3b}
.sq.tg::after{content:"";position:absolute;inset:0;border:6px solid rgba(242,193,78,.55);border-radius:50%}
.wht{color:#f6f2e8}.brd{color:#2a2118}
@media(max-width:560px){#board{grid-template-columns:repeat(8,48px);grid-auto-rows:48px}.sq{font-size:30px}}
</style>
</head>
<body>
<h1>CHESS 8081</h1>
<div class="bar">
<button data-action="new">Новая партия</button>
<span id="status"></span>
</div>
<div id="board"></div>
<script>
const board=document.getElementById("board"),statusEl=document.getElementById("status");
const KN=[[-2,-1],[-2,1],[-1,-2],[-1,2],[1,-2],[1,2],[2,-1],[2,1]];
const DIAG=[[1,1],[1,-1],[-1,1],[-1,-1]],ORTH=[[1,0],[-1,0],[0,1],[0,-1]];
const ALL=DIAG.concat(ORTH);
const GL={wr:"\u2656",wn:"\u2658",wb:"\u2657",wq:"\u2655",wk:"\u2654",wp:"\u2653",br:"\u265C",bn:"\u265E",bb:"\u265D",bq:"\u265B",bk:"\u265A",bp:"\u265F"};
let B=[],sel=-1,tg=[],turn="w",over=null,ep=null,cast={wk:true,bk:true,wq:true,bq:true};

function init(){
  B=[];const f="rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR";
  for(const ch of f){
    if(ch>="1"&&ch<="9"){for(let k=0;k<+ch;k++)B.push(null);}
    else B.push({c:ch===ch.toUpperCase()?"w":"b",t:ch.toLowerCase()});
  }
  sel=-1;tg=[];turn="w";over=null;ep=null;cast={wk:true,bk:true,wq:true,bq:true};render();
}

function moves(i){
  const p=B[i],r=(i-(i%8))/8,c=i%8,out=[];
  if(p.t==="p"){
    const d=p.c==="w"?-1:1,f=r+d;
    if(!B[f*8+c]){out.push([f*8+c]);const f2=r+2*d;if(!B[f2*8+c])out.push([f2*8+c]);}
    for(const dc of[-1,1]){const cc=c+dc;if(cc<0||cc>7)continue;const j=f*8+cc,q=B[j];if(q&&q.c!==p.c)out.push([j]);}
  } else if(p.t==="n"){for(const[dr,dc]of KN){const rr=r+dr,cc=c+dc;if(rr<0||rr>7||cc<0||cc>7)continue;const q=B[rr*8+cc];if(!q||q.c!==p.c)out.push([rr*8+cc]);}}
  else{
    const dirs=p.t==="r"?ORTH:p.t==="b"?DIAG:ALL;
    for(const[dr,dc]of dirs){let rr=r+dr,cc=c+dc;
      while(rr>=0&&rr<=7&&cc>=0&&cc<=7){const j=rr*8+cc,q=B[j];
        if(!q)out.push([j]);else{if(q.c!==p.c)out.push([j]);break;}
        rr+=dr;cc+=dc;}}
  }
  return out;
}

function attacked(b,idx,by){
  for(let i=0;i<64;i++){const p=b[i];if(!p||p.c!==by)continue;
    const r=(i-(i%8))/8,c=i%8;
    if(p.t==="p"){const d=p.c==="w"?-1:1;for(const dc of[-1,1]){const cc=c+dc;if(cc<0||cc>7)continue;if((r+d)*8+cc===idx)return true;}continue;}
    if(p.t==="n"||p.t==="k"){for(const[dr,dc]of(p.t==="n"?KN:ALL)){const rr=r+dr,cc=c+dc;if(rr<0||rr>7||cc<0||cc>7)continue;if(rr*8+cc===idx)return true;}continue;}
    const dirs=p.t==="r"?ORTH:p.t==="b"?DIAG:ALL;
    for(const[dr,dc]of dirs){let rr=r+dr,cc=c+dc;
      while(rr>=0&&rr<=7&&cc>=0&&cc<=7){if(rr*8+cc===idx)return true;if(b[rr*8+cc])break;rr+=dr;cc+=dc;}}
  }
  return false;
}

function kingIdx(b,color){for(let i=0;i<64;i++)if(b[i]&&b[i].t==="k"&&b[i].c===color)return i;return -1;}
function clone(b){return b.map(x=>x?{c:x.c,t:x.t}:null);}

function legal(i){
  const p=B[i],res=[];
  for(const j of moves(i)){const b=clone(B);b[i]=null;b[j]=(p.t==="p"&&((j-(j%8))/8)===0||(p.t==="p"&&(j-(j%8))/8)===7)?{c:p.c,t:"q"}:{c:p.c,t:p.t};
    const k=kingIdx(b,p.c);if(k>=0&&!attacked(b,k,p.c==="w"?"b":"w"))res.push(j);}
  return res;
}

function anyLegal(color){for(let i=0;i<64;i++){const p=B[i];if(p&&p.c===color&&legal(i).length)return true;}return false;}

function doMove(from,to){
  const p=B[from],r=(to-(to%8))/8;
  let cap=null;
  if(p.t==="p"&&ep!==null&&Math.abs(to-ep)===8&&((from-(from%8))/8)===(p.c==="w"?6:1)){cap=ep+(p.c==="w"?8:-8);B[cap]=null;}
  B[to]=p.t==="p"&&(r===0||r===7)?{c:p.c,t:"q"}:{c:p.c,t:p.t};
  if(p.t==="k"&&Math.abs(to-from)===2){const side=to>from?3:1;B[from+side]=null;}
  ep=p.t==="p"&&Math.abs(to-from)===16?(p.c==="w"?to+8:to-8):null;
  if(p.t==="k"){if(p.c==="w")cast.wq=false;else cast[p.c==="w"?"wk":"bk"]=false;}
  else if(p.t==="r"){const rr=(from-(from%8))/8,cc=from%8;if(rr===0&&cc===0)cast[from===7?"wq":"wq"]=false;if(rr===7&&cc===0)cast.bq=false;}
  turn=p.c==="w"?"b":"w";sel=-1;tg=[];render();
}

function render(){/* ... */}
</script>
</body>
</html>"""
