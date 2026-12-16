const K = {up:false,down:false,left:false,right:false}; // dpad (любой)
// клавиши
let catManual=false, tankManual=false;
if (side==='cat') {
  catManual = wasd.x||wasd.y || dpadAny;
  tankManual = arrows.any || fireHeld;   // подхват танка с ПК
} else {
  tankManual = dpadAny || wasd.x||wasd.y || arrows.any;
  catManual = false; // ИИ, если нажмёшь WASD -> ? 
}
