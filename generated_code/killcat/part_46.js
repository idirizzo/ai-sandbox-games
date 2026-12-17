const cv = document.getElementById("cv");
const ctx = cv.getContext("2d");
const W = 960, H = 540;
const MARGIN = 30;
const CAT_SPEED = 330, TANK_SPEED = 165, TURN_RATE = 2.2, SHELL_SPEED = 470;

let side = "cat";
let catScore = 0, tankScore = 0, catTimer = 0;
let shells = [], flashes = [];
const cat = { x: 300, y: H / 2, vx: 0, vy: 0, face: 0 };
const tank = { x: W - 260, y: H / 2, angle: Math.PI, cd: 0 };

function spawnCat() {
  cat.x = 140 + Math.random() * (W - 280);
  cat.y = 90 + Math.random() * (H - 180);
  cat.vx = cat.vy = 0;
}
function reset() {
  catScore = tankScore = catTimer = 0;
  shells = []; flashes = []; spawnCat();
  tank.x = W - 260; tank.y = H / 2; tank.angle = Math.PI; tank.cd = 0;
}
