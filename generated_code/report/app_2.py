function drawTank() {
  ctx.save(); ctx.translate(tank.x, tank.y); ctx.rotate(tank.angle);
  ctx.fillStyle = "#39435a";
  rr(-28, -26, 56, 12, 5); ctx.fill();
  rr(-28, 14, 56, 12, 5); ctx.fill();
  ctx.fillStyle = "#5f7ba6";
  rr(-24, -18, 48, 36, 7); ctx.fill();
  ctx.fillStyle = "#c9d7ee";
  ctx.fillRect(6, -4, 34, 8);
  ctx.fillStyle = "#8fb0dd";
  ctx.beginPath(); ctx.arc(-2, 0, 12, 0, 6.283); ctx.fill();
  ctx.restore();
}

function drawShell(s) {
  ctx.save();
  ctx.shadowColor = "#ffd166"; ctx.shadowBlur = 10;
  ctx.fillStyle = "#ffd166";
  ctx.beginPath(); ctx.arc(s.x, s.y, 6, 0, 6.283); ctx.fill();
  ctx.restore();
}

function draw() {
  ctx.fillStyle = "#171c28"; ctx.fillRect(0, 0, W, H);
  ctx.strokeStyle = "rgba(255,255,255,0.04)"; ctx.lineWidth = 1;
  for (let x = 60; x < W; x += 60) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H); ctx.stroke(); }
  for (let y = 60; y < H; y += 60) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke(); }

  for (const f of flashes) {
    const p = Math.min(1, f.t / 0.5);

⚠️ Ответ достиг лимита 16384 токенов — напиши «продолжи», чтобы получить остаток.
