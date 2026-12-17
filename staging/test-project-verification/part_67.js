document.querySelector('#board').addEventListener('click', e=>{
  const el = e.target.closest('.sq'); if(!el) return;
  const i = +el.dataset.i, p = st.board[i];
  if(sel>=0 && st.legal.some(m=>m[0]===sel && m[1]===i)){ send('/move',{from:sel,to:i}); sel=-1; }
  else if(p && (p===p.toUpperCase()) === (st.turn==='w')){ sel = (sel===i? -1 : i); }
  else sel = -1;
  render(st);
});
