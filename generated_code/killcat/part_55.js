function fire() {
  if (shells.length >= 5) return;
  const c = Math.cos(tank.angle), s = Math.sin(tank.angle);
  shells.push({ x: tank.x + c * 40, y: tank.y + s * 40, vx: c * SHELL_SPEED, vy: s * SHELL_SPEED });
}
