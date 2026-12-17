document.querySelectorAll('#board .sq').forEach(el => el.addEventListener('click', () => {
  const i = +el.dataset.i;
  ...
}));
