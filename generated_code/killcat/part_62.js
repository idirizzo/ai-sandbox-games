for (const f of flashes) {
  const p = f.t / 0.5;
  ctx.globalAlpha = 1 - p;
  ctx.fillStyle = "#ffd166";
  ctx.beginPath(); ctx.arc(f.x, f.y, 20 + p * 40, 0, 7); ctx.fill();
  ctx.globalAlpha = 1;
}
