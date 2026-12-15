function render(){
  let h="";
  for(let i=0;i<64;i++){
    const p=B[i],r=(i-(i%8))/8,c=i%8;
    const light=(r+c)%2===0;
    let cls="sq "+(light?"light":"dark");
    if(i===sel)cls+=" sel";
    if(tg.includes(i))cls+=" tg";
    const k=kingIdx(B,turn);
    if(k>=0&&attacked(B,k,turn)&&i===k)cls+=" chk";
    h+="<div class='"+cls+"' data-square='"+i+"'>"+(p?"<span class='"+(p.c==="w"?"wht":"brd")+"'>"+GL[p.c+p.t]+"</span>":"")+"</div>";
  }
  board.innerHTML=h;
  statusEl.textContent=over||(turn==="w"?"Ход: белые":"Ход: чёрные");
}

board.addEventListener("click",e=>{
  const sq=e.target.closest("[data-square]");if(!sq)return;
  const i=+sq.dataset.square;
  if(over){init();return;}
  if(sel>=0&&tg.includes(i)){doMove(sel,i);return;}
  const p=B[i];
  if(p&&p.c===turn){sel=i;tg=legal(i);}else{sel=-1;tg=[];}
  render();
});

document.querySelectorAll("[data-action]").forEach(b=>b.addEventListener("click",()=>{if(b.dataset.action==="new")init();}));
init();
