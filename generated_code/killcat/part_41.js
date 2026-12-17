function drawCat(){
  ctx.save(); ctx.translate(cat.x,cat.y); ctx.rotate(cat.face);
  // хвост
  ctx.strokeStyle='#e8974a'; ctx.lineWidth=6; ctx.lineCap='round';
  ctx.beginPath(); ctx.moveTo(-16,0); ctx.quadraticCurveTo(-34,-4,-30,-20); ctx.stroke();
  // уши (треугольники)
  ctx.fillStyle='#f5b061';
  ears: [[-2,-18],[ -2,18]] -> треугольник с вершиной наружу
  ctx.beginPath(); ctx.moveTo(4,-13); ctx.lineTo(16,-20); ctx.lineTo(14,-6); closePath fill;
  mirror для y.
  // тело
  ctx.fillStyle='#f5a04a'; circle r=19
  // глаза
  ctx.fillStyle='#2b2233'; two dots at (8,-7),(8,7)
  ctx.restore();
}
