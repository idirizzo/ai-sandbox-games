document.querySelectorAll('button[data-btn]').forEach(b => {
  const id = b.dataset.btn;
  const press = () => { btnHeld.add(id); b.classList.add('on'); };
  const release = () => { btnHeld.delete(id); b.classList.remove('on'); };
  b.addEventListener('pointerdown', e => { 
     if (id === 'restart') { reset(); return; }   // hmm, но лучше и held для подсветки
     press();
  });
  ...
});
