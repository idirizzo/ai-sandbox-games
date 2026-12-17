function render(st){
  const sqs = document.querySelectorAll('#board .sq');
  st.legal.forEach(...)  // build target set
  sqs.forEach(el => {
    const i = +el.dataset.i;
    const p = st.board[i];
    el.className = 'sq' + ((i//8 + i%8) % 2 ? ' dark' : ' light') + (sel===i?' sel':'');
    el.innerHTML = ...glyph or '' plus label
  });
}
