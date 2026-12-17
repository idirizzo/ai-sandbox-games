ctx.save(); translate; rotate(angle);
// гусеницы: два rounded rect по бокам (y ±16)
ctx.fillStyle='#3f4a5c'; roundRect(-26,-24,52,10) и (-26,14,...)
// корпус
ctx.fillStyle='#5b7aa8'; roundRect(-22,-16,44,32, 6)
// башня круг r=11 #7fa3d6
// ствол: rect от (0,-3) до (34,3)? 
ctx.fillStyle='#c9d7ee'; ctx.fillRect(8,-3.5,30,7);
