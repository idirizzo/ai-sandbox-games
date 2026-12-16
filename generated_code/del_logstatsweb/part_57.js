(function () {
  var REFRESH_MS = 10000;
  var auto = document.getElementById("auto");
  var timer = null;
  function esc(s) { return String(s == null ? "" : s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;"); }
  function bytes(n){ ... same as python human_bytes }
  function avatarStyle(hue){ return "background:linear-gradient(135deg,hsl(" + hue + ",72%,46%),hsl(" + ((hue+28)%360) + ",66%,34%))"; }
  function initials(name){ var t = String(name||"?").trim(); if(!t) return "?"; var parts = t.split(/[\s_.-]+/).filter(Boolean); var r = (parts.length>1? parts[0][0]+(parts[1][0]||"") : t.slice(0,2)).toUpperCase(); return r; }
  function renderTotals(t){ ... set textContent of #v-files etc }
  function renderUsers(users){ grid.innerHTML = users.map(card).join("") || empty }
  async function refresh(){ try{ var r= await fetch("/api/stats",{cache:"no-store"}); if(!r.ok) throw new Error(r.status); var d=await r.json(); renderTotals(d.totals); renderUsers(d.users||[]); document.getElementById("stamp").textContent = "обновлено " + ...; }catch(e){...} }
  function loop(){ timer = setInterval(refresh, REFRESH_MS); }
  auto.addEventListener("change", function(){ if(auto.checked) loop(); else clearInterval(timer); });
  document.getElementById("btn-refresh").addEventListener("click", refresh);
})();
