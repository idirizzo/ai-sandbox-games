function moveCat(dt, ctl) {
  let vx=0, vy=0;
  if (ctl.up) vy-=1; ... 
  const len = Math.hypot(vx,vy);
  if (len>0){ vx/=len; vy/=len; }
  cat.vx += (vx*CAT_SPEED - cat.vx)*Math.min(1, dt*12); // сглаживание
  cat.x += cat.vx*dt; ...
}
