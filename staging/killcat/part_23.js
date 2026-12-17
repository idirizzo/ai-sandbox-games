const cv = document.getElementById('cv');
const ctx = cv.getContext('2d');
const W = 960, H = 540;
const WALL = 18; // отступ стен (визуально рамка)
const MARGIN = 34; // ограничение для сущностей

let side = 'cat';
let catScore = 0, tankScore = 0, catTimer = 0;
let flashes = [];
let shells = [];

const cat = {x:250,y:H/2,vx:0,vy:0,face:0,r:22};
const tank = {x:760,y:H/2,angle:Math.PI,turret:Math.PI,fwd:0,turn:0,cd:0};

function reset(){ catScore=0; tankScore=0; catTimer=0; flashes=[]; shells=[]; spawnCat(); tank.x=W-200;tank.y=H/2;tank.angle=Math.PI;tank.turret=Math.PI;tank.cd=0; }
function spawnCat(){ cat.x = 120+Math.random()*(W-240); cat.y = 90+Math.random()*(H-180); cat.vx=cat.vy=0; }
