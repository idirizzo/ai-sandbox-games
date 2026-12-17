b.addEventListener('pointerdown', () => {
   if (id === 'restart') { reset(); flashBtn(b); return; }
   if (id === 'side') { toggleSide(); return; }
   btnHeld.add(id); b.classList.add('on');
});
['pointerup','pointerleave','pointercancel'].forEach(ev => b.addEventListener(ev, () => { btnHeld.delete(id); b.classList.remove('on'); }));
