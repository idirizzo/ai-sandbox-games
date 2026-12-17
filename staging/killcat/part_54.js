tank.angle += turn * TURN_RATE * dt;   // для ручного
  tank.x += Math.cos(tank.angle) * fwd * TANK_SPEED * dt;
  tank.y += Math.sin(tank.angle) * fwd * TANK_SPEED * dt;
  clamp tank (MARGIN+? ) — танк больше, отступ 34.
