const inp = inputSet();
let catManual, tankManual;
if (side === 'cat') {
  catManual = inp.up||inp.down||inp.left||inp.right;
  tankManual = inp.arrows || inp.fire;   // ПК-подхват танка
} else {
  tankManual = inp.up||inp.down||inp.left||inp.right||inp.fire||inp.arrows;
  catManual = k('KeyW')||k('KeyA')||k('KeyS')||k('KeyD');  // ПК-подхват кота
}
