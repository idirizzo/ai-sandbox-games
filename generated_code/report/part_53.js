} else {
    const dx = cat.x - tank.x, dy = cat.y - tank.y;
    const dist = Math.hypot(dx, dy);
    const lead = 0.35;
    const px = cat.x + cat.vx * lead, py = cat.y + cat.vy * lead;
    let want = Math.atan2(py - tank.y, px - tank.x);
    let diff = norm(want - tank.angle);
    if (diff > TURN_RATE * dt) tank.angle += TURN_RATE * dt;
    else if (diff < -TURN_RATE * dt) tank.angle -= TURN_RATE * dt;
    else tank.angle = want;
    fwd = clamp((dist - 300) / 150, -1, 1);
    turn = 0;
    tank.cd -= dt;
    if (tank.cd <= 0 && dist < 520) { fire(); tank.cd = 0.75; }
  }
