function norm(a) { while (a > Math.PI) a -= 2*Math.PI; while (a < -Math.PI) a += 2*Math.PI; return a; }
function clamp(v, a, b) { return v < a ? a : v > b ? b : v; }
