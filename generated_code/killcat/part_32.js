function inputSet() {
  const b = id => btnHeld.has(id);
  const k = c => keyHeld.has(c);
  return {
    up: b('up') || k('KeyW'), down: b('down')||k('KeyS'),
    left: b('left')||k('KeyA'), right: b('right')||k('KeyD'),
    fire: b('fire') || k('Space') || k('Enter'),
    arrows: k('ArrowUp')||k('ArrowDown')||k('ArrowLeft')||k('ArrowRight'),
  };
}
