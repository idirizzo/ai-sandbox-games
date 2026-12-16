if (tankManual) {
    const up = i.up || keyHeld.has("ArrowUp");
    const dn = i.down || keyHeld.has("ArrowDown");
    const lf = i.left || keyHeld.has("ArrowLeft");
    const rt = i.right || keyHeld.has("ArrowRight");
    if (up) fwd += 1; if (dn) fwd -= 1;
    if (lf) turn -= 1; if (rt) turn += 1;
  } else {
    // ИИ
    ...
  }
