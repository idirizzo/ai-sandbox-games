let fwd=0, turn=0;
if (inp.up) fwd+=1; if(inp.down) fwd-=1;
if (inp.left) turn-=1; if(inp.right) turn+=1;
tank.angle += turn*TANK_TURN*dt;
tank.x += Math.cos(tank.angle)*fwd*TANK_SPEED*dt;
...
