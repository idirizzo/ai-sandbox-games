const REFRESH_MS = 10000;
function esc(s){...}
async function refresh(){ const r = await fetch('/api/stats',{cache:'no-store'}); const d = await r.json(); renderTotals(d.totals); renderUsers(d.users); stamp.textContent = ... }
