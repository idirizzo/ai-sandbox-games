for (let k = shells.length - 1; k >= 0; k--) {
    const s = shells[k];
    s.x += s.vx * dt; s.y += s.vy * dt;
    if (s.x < -20 || s.x > W + 20 || s.y < -20 || s.y > H + 20) { shells.splice(k, 1); continue; }
    const dx = s.x - cat.x, dy = s.y - cat.y;
    if (dx * dx + dy * dy < 676) {   // 26^2
      tankScore++; catTimer = 0; flashes.push({x:cat.x,y:cat.y,t:0}); spawnCat(); shells.splice(k,1);
    }
  }
