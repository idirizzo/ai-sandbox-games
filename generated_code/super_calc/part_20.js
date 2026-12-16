keys.addEventListener('click', e => {
  const b = e.target.closest('button');
  if (!b) return;
  if (b.dataset.d !== undefined) pressDigit(b.dataset.d);
  else if (b.dataset.op !== undefined) pressOp(b.dataset.op);
  else if (b.id === 'clear') reset();
  else if (b.dataset.eq !== undefined) equals();
});
