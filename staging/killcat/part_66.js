function drawTank() {
  ctx.save(); ctx.translate(tank.x, tank.y); ctx.rotate(tank.angle);
  // гусеницы
  ctx.fillStyle = "#39435a";
  rr(-28, -26, 56, 12, 5); ctx.fill();
  rr(-28, 14, 56, 12, 5); ctx.fill();
  // корпус
  ctx.fillStyle = "#5f7ba6";
  rr(-24, -18, 48, 36, 7); ctx.fill();
  // ствол
  ctx.fillStyle = "#c9d7ee";
  ctx.fillRect(6, -4, 34, 8);
  // башня
  ctx.fillStyle = "#8fb0dd";
  ctx.beginPath(); ctx.arc(-2, 0, 12, 0, 6.283); ctx.fill();
  ctx.restore();
}
