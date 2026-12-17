const btnHeld = new Set();
const keyHeld = new Set();
window.addEventListener('keydown', e => {
  if (e.code === 'KeyR') { reset(); return; }
  if (['ArrowUp','ArrowDown','ArrowLeft','ArrowRight','Space','Enter'].includes(e.code)) {
    keyHeld.add(e.code); e.preventDefault();
  } else if (['KeyW','KeyA','KeyS','KeyD'].includes(e.code)) { keyHeld.add(e.code); e.preventDefault(); }
});
window.addEventListener('keyup', e => keyHeld.delete(e.code));
