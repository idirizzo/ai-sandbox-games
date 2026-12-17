const btnHeld = new Set(), keyHeld = new Set();
document.querySelectorAll("button[data-btn]").forEach(b => {
  const id = b.dataset.btn;
  b.addEventListener("pointerdown", () => {
    if (id === "restart") { reset(); pulse(b); return; }
    if (id === "side") { side = side === "cat" ? "tank" : "cat"; label(); pulse(b); return; }
    btnHeld.add(id); b.classList.add("on");
  });
  ["pointerup", "pointerleave", "pointercancel"].forEach(ev =>
    b.addEventListener(ev, () => { btnHeld.delete(id); b.classList.remove("on"); }));
});
function pulse(b) { b.classList.add("on"); setTimeout(() => b.classList.remove("on"), 140); }

window.addEventListener("keydown", e => {
  if (e.code === "KeyR") { reset(); return; }
  const map = ["ArrowUp","ArrowDown","ArrowLeft","ArrowRight","Space","Enter","KeyW","KeyA","KeyS","KeyD"];
  if (map.includes(e.code)) { keyHeld.add(e.code); e.preventDefault(); }
});
window.addEventListener("keyup", e => keyHeld.delete(e.code));
window.addEventListener("blur", () => { btnHeld.clear(); keyHeld.clear(); document.querySelectorAll("button[data-btn]").forEach(b=>b.classList.remove("on")); });

function label() { document.getElementById("sideBtn").textContent = side === "cat" ? "Играю за Кота — танк под ИИ" : "Играю за Танка — кот под ИИ"; }
label();
