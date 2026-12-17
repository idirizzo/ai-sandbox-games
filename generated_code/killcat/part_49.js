function update(dt) {
  const i = inp();
  let catManual, tankManual;
  if (side === "cat") {
    catManual = i.up || i.down || i.left || i.right;
    tankManual = i.arrows || i.fire;
  } else {
    tankManual = i.up || i.down || i.left || i.right || i.fire || i.arrows;
    catManual = keyHeld.has("KeyW")||keyHeld.has("KeyA")||keyHeld.has("KeyS")||keyHeld.has("KeyD");
  }

  // --- кот ---
  if (catManual) {
    let vx = 0, vy = 0;
    if (i.up) vy -= 1; if (i.down) vy += 1;
    if (i.left) vx -= 1; if (i.right) vx += 1;
    const len = Math.hypot(vx, vy);
    const tx = len ? vx / len * CAT_SPEED : 0, ty = len ? vy / len * CAT_SPEED : 0;
    cat.vx += (tx - cat.vx) * Math.min(1, dt * 14);
    cat.vy += (ty - cat.vy) * Math.min(1, dt * 14);
  } else {
    let ax = cat.x - tank.x, ay = cat.y - tank.y;
    const d = Math.hypot(ax, ay) || 1;
    ax /= d; ay /= d;
    for (const s of shells) {
      const dx = cat.x - s.x, dy = cat.y - s.y;
      const dd = Math.hypot(dx, dy);
      if (dd < 250 && dd > 0.1) { const w = 1 + (250 - dd) / 70; ax += dx / dd * w; ay += dy / dd * w; }
    }
    if (cat.x < MARGIN + 80) ax += 1.4;
    if (cat.x > W - MARGIN - 80) ax -= 1.4;
    if (cat.y < MARGIN + 80) ay += 1.4;
    if (cat.y > H - MARGIN - 80) ay -= 1.4;
    const len = Math.hypot(ax, ay);
    cat.vx = len ? ax / len * CAT_SPEED : 0;
    cat.vy = len ? ay / len * CAT_SPEED : 0;
  }
  cat.x += cat.vx * dt; cat.y += cat.vy * dt;
  if (cat.x < MARGIN) { cat.x = MARGIN; cat.vx = 0; }
  ...
