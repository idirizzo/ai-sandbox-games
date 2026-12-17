function fire() {
  if (shells.length >= 4) return;
  shells.push({x: tank.x + Math.cos(tank.angle)*38, y: tank.y + Math.sin(tank.angle)*38, vx: Math.cos(tank.angle)*SHELL_SPEED, vy: Math.sin(tank.angle)*SHELL_SPEED});
}
