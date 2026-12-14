// --- было: враги стреляли сквозь всё, пули жили вечно, волна не закрывалась ---
function update(dt){
  const p=S.p;
  if(keys.has("a")||keys.has("arrowleft"))p.a-=2.6*dt;
  if(keys.has("d")||keys.has("arrowright"))p.a+=2.6*dt;
  const th=(keys.has("w")||keys.has("arrowup")?1:0)-(keys.has("s")||keys.has("arrowdown")?1:0);
  p.x=Math.max(18,Math.min(702,p.x+Math.cos(p.a)*th*160*dt));
  p.y=Math.max(18,Math.min(462,p.y+Math.sin(p.a)*th*160*dt));
  p.cd-=dt;
  if((keys.has(" ")||keys.has("e"))&&p.cd<=0&&!S.paused){shoot(p,10);p.cd=0.35;}

  for(const e of S.en){
    const dx=p.x-e.x,dy=p.y-e.y,d=Math.hypot(dx,dy)||1;
    e.a=Math.atan2(dy,dx);
    if(d>90){e.x+=dx/d*70*dt;e.y+=dy/d*70*dt;}
    e.cd-=dt;
    if(e.cd<=0&&d<430&&!S.paused){shoot(e,8);e.cd=1.6+Math.random();}
  }

  for(const b of S.bul){b.x+=b.vx*dt;b.y+=b.vy*dt;}
  S.bul=S.bul.filter(b=>b.x>0&&b.x<720&&b.y>0&&b.y<480);   // вылет за границу

  for(let i=S.bul.length-1;i>=0;i--){                        // попадания по врагам
    const b=S.bul[i];let hit=false;
    for(const e of S.en){if(Math.hypot(b.x-e.x,b.y-e.y)<20){e.hp-=b.d;if(e.hp<=0){S.score+=15;hit=true;}break;}}
    if(hit)S.bul.splice(i,1);
  }
  for(let i=S.bul.length-1;i>=0;i--){                        // попадания по игроку
    const b=S.bul[i];if(Math.hypot(b.x-p.x,b.y-p.y)<22){p.hp-=b.d;S.bul.splice(i,1);}
  }

  if(S.en.length===0&&S.wave>0){S.wave++;spawnWave();p.hp=Math.min(100,p.hp+20);} // волна закрывается
  if(p.hp<=0){p.hp=0;S.paused=true;}
}
