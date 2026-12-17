function aiTank(dt) {
  const dx = cat.x - tank.x, dy = cat.y - tank.y;
  const dist = Math.hypot(dx,dy);
  let want = Math.atan2(dy,dx);
  let diff = norm(want - tank.angle);
  const turnRate = 2.0;
  if (diff > turnRate*dt) tank.angle += turnRate*dt;
  else if (diff < -turnRate*dt) tank.angle -= turnRate*dt;
  else tank.angle = want;
  let fwd = clamp((dist-300)/140, -1, 1);   // держит дистанцию ~300
  tank.x += Math.cos(tank.angle)*fwd*TANK_SPEED*dt;
  ...
  tank.cd -= dt;
  if (tank.cd <= 0 && dist < 520) { fire(); tank.cd = 0.6; }
}
