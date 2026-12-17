const inp = () => ({
  up: btnHeld.has("up") || keyHeld.has("KeyW"),
  down: btnHeld.has("down") || keyHeld.has("KeyS"),
  left: btnHeld.has("left") || keyHeld.has("KeyA"),
  right: btnHeld.has("right") || keyHeld.has("KeyD"),
  fire: btnHeld.has("fire") || keyHeld.has("Space") || keyHeld.has("Enter"),
  arrows: keyHeld.has("ArrowUp")||keyHeld.has("ArrowDown")||keyHeld.has("ArrowLeft")||keyHeld.has("ArrowRight"),
});
