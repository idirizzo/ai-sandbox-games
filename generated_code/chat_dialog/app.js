/* Chat POC v3 - рендер диалога и галереи изображений */
const $ = (id) => document.getElementById(id);
const state = { files: [], current: "", images: [], lbIndex: 0 };

function esc(s) {
  return String(s == null ? "" : s)
    .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;").replace(/'/g, "&#39;");
}

function fmtSize(bytes) {
  const n = Number(bytes) || 0;
  if (n < 1024) return n + " B";
  if (n < 1024 * 1024) return (n / 1024).toFixed(1) + " KB";
  return (n / (1024 * 1024)).toFixed(2) + " MB";
}

function fmtTime(ts) {
  const d = new Date((Number(ts) || 0) * 1000);
  return isNaN(d) ? "" : d.toLocaleString("ru-RU");
}

async function getJSON(url) {
  const res = await fetch(url, { cache: "no-store" });
  if (!res.ok) throw new Error("HTTP " + res.status + " -> " + url);
  return res.json();
}

/* ---------- вкладки ---------- */
function setTab(name) {
  $("tab-chat").classList.toggle("active", name === "chat");
  $("tab-img").classList.toggle("active", name === "img");
  $("view-chat").hidden = name !== "chat";
  $("view-img").hidden = name !== "img";
  localStorage.setItem("cd3.tab", name);
}

/* ---------- список файлов ---------- */
function renderFiles() {
  const box = $("files");
  if (!state.files.length) {
    box.innerHTML = '<div class="empty">В папке <b>chat_logs</b> нет логов.</div>';
    return;
  }
  box.innerHTML = state.files.map(function (f) {
    const active = f.name === state.current ? " active" : "";
    return '<div class="card' + active + '" data-name="' + esc(f.name) + '">' +
      '<div class="name">' + esc(f.name) + '</div>' +
      '<div class="meta">' + fmtSize(f.size) + ' &middot; ' + esc(fmtTime(f.mtime)) + '</div></div>';
  }).join("");

  box.querySelectorAll(".card").forEach(function (card) {
    card.addEventListener("click", function () { openLog(card.getAttribute("data-name")); });
  });
}

/* ---------- диалог ---------- */
function renderDialog(data) {
  const chat = $("chat");
  let html = "";

  if (!data.roles_detected) {
    html += '<div class="notice">Роли в этом файле не распознаны &mdash; ' +
      'весь текст показан одним сообщением. Добавьте маркеры <b>USER:</b> / <b>BOT:</b>.</div>';
  } else if (data.truncated) {
    html += '<div class="notice">Файл больше 200&nbsp;000 символов &mdash; ' +
      'показана только последняя часть.</div>';
  }

  const msgs = data.messages || [];
  if (!msgs.length) {
    chat.innerHTML = html + '<div class="empty">Файл пустой.</div>';
    return;
  }

  let body = "";
  msgs.forEach(function (msg, i) {
    const role = msg.role || "user";
    const cls = role === "bot" ? "msg-bot" : role === "system" ? "msg-user" : "msg-user";
    let inner = "";

    if ((msg.blocks || []).length) {
      msg.blocks.forEach(function (b) {
        inner += b.kind === "meta"
          ? '<div class="line-meta">' + esc(b.text) + '</div>'
          : '<div class="line-body">' + esc(b.text) + '</div>';
      });
    } else if (!inner) {
      inner = '<div class="line-body">&nbsp;</div>';
    }

    const meta = msg.meta || {};
    let tags = [];
    Object.keys(meta).forEach(function (k) { tags.push(k.toUpperCase() + ": " + esc(meta[k])); });

    body += '<div class="msg ' + cls + '">' +
      '<div class="bubble">' +
      '<span class="role-tag">#' + (i + 1) + ' &middot; ' + esc(role) + '</span>' +
      inner +
      (tags.length ? '<div class="line-meta">' + tags.join(" &middot; ") + '</div>' : '') +
      '</div></div>';
  });

  chat.innerHTML = html + body;
}

async function openLog(name) {
  state.current = name;
  localStorage.setItem("cd3.file", name);
  $("fileTitle").textContent = name;
  renderFiles();
  try {
    const data = await getJSON("/api/log?name=" + encodeURIComponent(name));
    renderDialog(data);
  } catch (err) {
    $("chat").innerHTML = '<div class="empty">Ошибка загрузки: ' + esc(err.message) + '</div>';
  }
}

/* ---------- галерея ---------- */
function renderGallery() {
  const box = $("gallery");
  if (!state.images.length) {
    box.innerHTML = '<div class="empty">Изображения не найдены. Проверьте папки ' +
      '<b>chat_logs</b>, <b>images</b>, <b>media</b>.</div>';
    return;
  }
  box.innerHTML = state.images.map(function (im, i) {
    return '<div class="tile" data-i="' + i + '">' +
      '<img class="thumb" loading="lazy" src="' + esc(im.src) + '" alt="' + esc(im.name) + '">' +
      '<div class="name">' + esc(im.name) + '</div>' +
      '<div class="meta">' + fmtSize(im.size) + ' &middot; ' + esc(fmtTime(im.mtime)) + '</div></div>';
  }).join("");

  box.querySelectorAll(".tile").forEach(function (tile) {
    tile.addEventListener("click", function () { openLightbox(Number(tile.getAttribute("data-i"))); });
  });
}

async function loadImages() {
  const data = await getJSON("/api/images");
  state.images = data.items || [];
  $("imgCount").textContent = String(state.images.length);
  renderGallery();
}

/* ---------- lightbox ---------- */
function openLightbox(index) {
  if (!state.images.length) return;
  state.lbIndex = Math.max(0, Math.min(state.images.length - 1, index));
  paintLightbox();
  $("lightbox").hidden = false;
}

function paintLightbox() {
  const im = state.images[state.lbIndex];
  if (!im) return;
  $("lbImg").src = im.src;
  $("lbInfo").textContent = (state.lbIndex + 1) + " / " + state.images.length +
    " \u00B7 " + im.name + " \u00B7 " + fmtSize(im.size);
}

function stepLightbox(delta) {
  if ($("lightbox").hidden) return;
  const next = (state.lbIndex + delta + state.images.length) % state.images.length;
  state.lbIndex = next;
  paintLightbox();
}

function closeLightbox() { $("lightbox").hidden = true; }

/* ---------- инициализация ---------- */
async function refreshAll() {
  try {
    const files = await getJSON("/api/files");
    state.files = Array.isArray(files) ? files : [];
    renderFiles();
  } catch (err) {
    $("files").innerHTML = '<div class="empty">Ошибка: ' + esc(err.message) + '</div>';
  }
  try { await loadImages(); } catch (e) { /* галерея не критична */ }
}

document.addEventListener("DOMContentLoaded", function () {
  $("btn").addEventListener("click", refreshAll);
  $("tab-chat").addEventListener("click", function () { setTab("chat"); });
  $("tab-img").addEventListener("click", function () { setTab("img"); });
  $("lbPrev").addEventListener("click", function () { stepLightbox(-1); });
  $("lbNext").addEventListener("click", function () { stepLightbox(1); });
  $("lbClose").addEventListener("click", closeLightbox);

  document.addEventListener("keydown", function (e) {
    if ($("lightbox").hidden) return;
    if (e.key === "Escape") closeLightbox();
    else if (e.key === "ArrowLeft") stepLightbox(-1);
    else if (e.key === "ArrowRight") stepLightbox(1);
  });

  setTab(localStorage.getItem("cd3.tab") || "chat");
  refreshAll().then(function () {
    const saved = localStorage.getItem("cd3.file");
    if (saved && state.files.some(function (f) { return f.name === saved; })) openLog(saved);
  });
});
