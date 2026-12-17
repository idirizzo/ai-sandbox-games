function drawCat() {
  ctx.save(); ctx.translate(cat.x, cat.y); ctx.rotate(cat.face);
  // хвост
  ctx.strokeStyle = "#e0913f"; ctx.lineWidth = 6; ctx.lineCap = "round";
  ctx.beginPath(); ctx.moveTo(-15, 0); ctx.quadraticCurveTo(-34, -2, -30, -20); ctx.stroke();
  // уши
  ctx.fillStyle = "#f5b061";
  ctx.beginPath(); ctx.moveTo(8, -10); ctx.lineTo(20, -17); ctx.lineTo(19, -3); ctx.closePath(); ctx.fill();
  ctx.beginPath(); ctx.moveTo(8, 10); ctx.lineTo(20, 17); ctx.lineTo(19, 3); ctx.closePath(); ctx.fill();
  // тело
  ctx.fillStyle = "#f5a04a";
  ctx.beginPath(); ctx.arc(0, 0, 19, 0, 6.283); ctx.fill();
  // глаза
  ctx.fillStyle = "#2b2233";
  ctx.beginPath(); ctx.arc(9, -7, 3, 0, 6.283); ctx.fill();
  ctx.beginPath(); ctx.arc(9, 7,

⚠️ Ответ достиг лимита 16384 токенов — напиши «продолжи», чтобы получить остаток.
