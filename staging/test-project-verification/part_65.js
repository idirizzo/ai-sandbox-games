let st = window.STATE, sel = -1;
function build(){ const b=document.querySelector('#board'); let h=''; for(let i=0;i<64;i++){h+=`<div class="sq" data-i="${i}"></div>`;} b.innerHTML=h; }
function render(s){
  st = s;
  const targets = new Set(); st.legal.forEach(p=>targets.add(p[1]));
  document.querySelectorAll('#board .sq').forEach(el=>{
    const i=+el.dataset.i, p=s.board[i];
    let cls='sq'+(((i>>3)+(i&7))%2?' dark':' light');
    if(sel===i) cls+=' sel';
    if(targets.has(i)) cls+=' dot';
    el.className=cls;
    let inner = p? `<span class="pc">${s.glyph[p]}</span>` : '';
    const r=i>>3, c=i&7;
    if(c===0) inner += `<span class="co rank">${8-r}</span>`;
    if(r===7) inner += `<span class="co file">${'abcdefgh'[c]}</span>`;
    el.innerHTML=inner;
  });
  // status + moves
  ...
}
