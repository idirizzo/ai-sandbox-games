function aiCat(dt) {
  let ax = cat.x - tank.x, ay = cat.y - tank.y;
  const d = Math.hypot(ax,ay)||1;
  ax /= d; ay /= d;   // от танка
  for (const s of shells) {
    const dx = cat.x - s.x, dy = cat.y - s.y;
    const dd = Math.hypot(dx,dy);
    if (dd < 240) { ax += dx/dd * (1 + (240-dd)/60); ay += dy/dd*(...); }
  }
  // стены
  if (cat.x < MARGIN+70) ax += 1.2;
  if (cat.x > W-MARGIN-70) ax -= 1.2;
  if (cat.y < MARGIN+70) ay += 1.2;
  if (cat.y > H-MARGIN-70) ay -= 1.2;
  const len = Math.hypot(ax,ay)||1;
  cat.vx = ax/len*CAT_SPEED; cat.vy = ay/len*CAT_SPEED;
  cat.x += cat.vx*dt; cat.y += cat.vy*dt; clamp...
}
