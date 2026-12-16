#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
chat_poc.py — POC-разбор логов чата HALDI в HTML-отчёт.

Формат блока в логе (между разделителями ====):

    [2025-01-01 12:00:00] chat_42 USER: вопрос
    ----
    многострочный текст вопроса
    [2025-01-01 12:00:31] HALDI (gpt-4o): ответ
    ----
    многострочный текст ответа

Исправления версии 1.0.0:
  * render() собран на модульном PAGE_TEMPLATE + .format(css=..., js=...),
    поэтому f-строки больше не склеиваются и кавычки не конфликтуют;
  * parse_block() находит ВСЕ заголовки [YYYY-MM-DD HH:MM:SS] внутри блока
    через re.finditer, а не только первый -> в отчёт попадают USER и HALDI;
  * в верхние карточки добавлены счётчики USER / HALDI / Прочее.

Запуск:
    python chat_poc.py --src D:\\Projects\\ai-sandbox\\chat_logs
    python chat_poc.py --src report.log --out report.html --open
"""

from __future__ import annotations

import argparse
import html
import os
import re
import sys
import webbrowser
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

VERSION = "1.0.0"

DEFAULT_SRC_DIR = r"D:\Projects\ai-sandbox\chat_logs"
DEFAULT_OUT_NAME = "chat_poc_report.html"
SRC_GLOBS = ("*.log", "*.txt")
ENCODINGS = ("utf-8", "utf-8-sig", "cp1251", "cp866")

# ------------------------------------------------------------------ #
# Регулярные выражения разбора
# ------------------------------------------------------------------ #

# Строка-разделитель блока: ==== или ---- из 3+ и более одинаковых знаков.
BLOCK_SEP_RE = re.compile(r"^[ \t]*={3,}[ \t]*$", re.MULTILINE)

# Заголовок сообщения: [YYYY-MM-DD HH:MM:SS] имя ROLE (meta):
HEADER_RE = re.compile(
    r"^[ \t]*\["
    r"(?P<ts>\d{4}-\d{2}-\d{2}[ \t]+\d{2}:\d{2}:\d{2})"
    r"[ \t]*\][ \t]*"
    r"(?P<role>[A-Za-z0-9_\-\. ]+?)"
    r"[ \t]*"
    r"(?:\((?P<meta>[^)]*)\))?"
    r"[ \t]*:?",
    re.MULTILINE,
)

# Разделитель ---- перед текстом сообщения.
TEXT_SEP_RE = re.compile(r"^[ \t]*-{4,}[ \t]*$", re.MULTILINE)

ROLE_USER_KEYS = ("user", "польз", "client")
ROLE_BOT_KEYS = ("haldi", "bot", "assistant", "ai", "model", "gpt")


# ------------------------------------------------------------------ #
# Модели данных
# ------------------------------------------------------------------ #

@dataclass
class Message:
    """Одно сообщение внутри блока."""

    role_kind: str          # USER | HALDI | OTHER
    label: str              # что напечатать в бейдже (USER, HALDI (gpt-4o), ...)
    ts_raw: str             # строка таймстемпа как в логе
    meta: str               # содержимое скобок после имени, если есть
    text: str               # текст сообщения
    index_in_block: int = 0

    @property
    def badge_class(self) -> str:
        return ROLE_BADGE_CLASS.get(self.role_kind, "msg--other")


ROLE_BADGE_CLASS = {
    "USER": "msg--user",
    "HALDI": "msg--haldi",
}


@dataclass
class Block:
    """Блок между разделителями ====."""

    index: int
    messages: List[Message] = field(default_factory=list)
    raw_size: int = 0

    @property
    def counts(self) -> Counter:
        counter: Counter = Counter()
        for message in self.messages:
            counter[message.role_kind] += 1
        return counter


@dataclass
class Stats:
    """Агрегированная статистика по всем файлам."""

    files: int = 0
    blocks: int = 0
    messages: int = 0
    user: int = 0
    haldi: int = 0
    other: int = 0
    chars: int = 0
    first_ts: str = ""
    last_ts: str = ""


# ------------------------------------------------------------------ #
# Разбор текста лога
# ------------------------------------------------------------------ #

def classify_role(role_raw: str, meta: str) -> Tuple[str, str]:
    """Определяет тип роли и метку для бейджа."""

    role_low = (role_raw or "").strip().lower()
    meta_low = (meta or "").strip().lower()
    label = (role_raw or "").strip() or "MESSAGE"

    for key in ROLE_USER_KEYS:
        if key in role_low:
            return "USER", label.upper()
    for key in ROLE_BOT_KEYS:
        if key in role_low or key in meta_low:
            return "HALDI", label.upper()
    # Фолбэк: если в скобках явно указан USER/HALDI.
    for key in ROLE_USER_KEYS:
        if key in meta_low:
            return "USER", label.upper()
    for key in ROLE_BOT_KEYS:
        if key in meta_low:
            return "HALDI", label.upper()
    return "OTHER", label.upper()


def extract_body(segment: str, header_end: int) -> str:
    """Текст сообщения: всё после строки ---- (или сразу после заголовка)."""

    separator = TEXT_SEP_RE.search(segment, header_end)
    if separator is not None:
        return segment[separator.end():].strip()
    return segment[header_end:].strip()


def parse_block(block_text: str) -> List[Message]:
    """
    Разбирает один блок и возвращает ВСЕ найденные сообщения.

    Внутри блока между ==== могут идти подряд несколько заголовков
    [YYYY-MM-DD HH:MM:SS] ... USER: / HALDI (...), у каждого свой ----
    перед текстом. Ищем все заголовки через finditer, границы сегмента
    берём от текущего заголовка до начала следующего (или до конца блока).
    """

    messages: List[Message] = []
    matches = list(HEADER_RE.finditer(block_text))
    for position, match in enumerate(matches):
        start = match.start()
        if position + 1 < len(matches):
            end = matches[position + 1].start()
        else:
            end = len(block_text)

        segment = block_text[start:end]
        role_raw = (match.group("role") or "").strip()
        meta = (match.group("meta") or "").strip()
        ts_raw = (match.group("ts") or "").strip()
        kind, label = classify_role(role_raw, meta)

        messages.append(
            Message(
                role_kind=kind,
                label=label,
                ts_raw=re.sub(r"[ \t]+", " ", ts_raw),
                meta=meta,
                text=extract_body(segment, match.end()),
                index_in_block=len(messages),
            )
        )
    return messages


def split_blocks(text: str) -> List[str]:
    """Режет текст на блоки по строкам-разделителям ====."""

    parts = [part.strip() for part in BLOCK_SEP_RE.split(text)]
    return [part for part in parts if part]


# ------------------------------------------------------------------ #
# Чтение файлов
# ------------------------------------------------------------------ #

def read_text(path: Path) -> str:
    """Читает файл с перебором кодировок (utf-8 / cp1251 / cp866)."""

    raw = path.read_bytes()
    for encoding in ENCODINGS:
        try:
            return raw.decode(encoding)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="replace")


def collect_sources(src: Path) -> List[Path]:
    """Собирает список файлов лога из папки или одного файла."""

    if src.is_file():
        return [src]
    found: List[Path] = []
    for pattern in SRC_GLOBS:
        found.extend(sorted(src.glob(pattern)))
    return found


# ------------------------------------------------------------------ #
# Сборка отчёта
# ------------------------------------------------------------------ #

def build_blocks(sources: Sequence[Path], limit: int) -> Tuple[List[Block], Stats]:
    """Парсит все файлы и возвращает блоки + статистику."""

    blocks: List[Block] = []
    stats = Stats(files=len(sources), chars=0)
    counter: Counter = Counter()
    stamps: List[str] = []

    for path in sources:
        text = read_text(path)
        stats.chars += len(text)
        chunks = split_blocks(text)
        if limit > 0 and len(blocks) + len(chunks) > limit:
            chunks = chunks[: max(0, limit - len(blocks))]
        for chunk in chunks:
            messages = parse_block(chunk)
            block = Block(index=len(blocks), messages=messages, raw_size=len(chunk))
            blocks.append(block)
            for message in messages:
                counter[message.role_kind] += 1
                if message.ts_raw:
                    stamps.append(message.ts_raw)

    stats.blocks = len(blocks)
    stats.messages = sum(counter.values())
    stats.user = counter.get("USER", 0)
    stats.haldi = counter.get("HALDI", 0)
    stats.other = counter.get("OTHER", 0)
    if stamps:
        stats.first_ts = min(stamps)
        stats.last_ts = max(stamps)
    return blocks, stats


# ------------------------------------------------------------------ #
# HTML-рендер (без склейки f-строк)
# ------------------------------------------------------------------ #

def render_message(message: Message) -> str:
    """Одна карточка сообщения."""

    meta_html = ""
    if message.meta:
        meta_html = (
            '<span class="msg__meta">' + html.escape(message.meta) + "</span>"
        )
    ts_html = ""
    if message.ts_raw:
        ts_html = (
            '<span class="msg__ts">' + html.escape(message.ts_raw) + "</span>"
        )
    return (
        '<div class="msg ' + message.badge_class + '" data-role="' + message.role_kind + '">'
        '<div class="msg__head">'
        '<span class="msg__role">' + html.escape(message.label) + "</span>"
        + meta_html
        + ts_html
        + "</div>"
        '<pre class="msg__body">' + html.escape(message.text) + "</pre>"
        "</div>"
    )


def render_block(block: Block) -> str:
    """Блок со всеми сообщениями USER / HALDI."""

    counts = block.counts
    summary = " | ".join(
        [
            "USER: {0}".format(counts.get("USER", 0)),
            "HALDI: {0}".format(counts.get("HALDI", 0)),
            "OTHER: {0}".format(counts.get("OTHER", 0)),
        ]
    )
    messages_html = "".join(render_message(message) for message in block.messages)
    return (
        '<section class="block" data-block="{index}">'
        '<header class="block__head">'
        '<span class="block__no">#{number}</span>'
        '<span class="block__summary">{summary}</span>'
        "</header>"
        '{messages}'
        "</section>"
    ).format(
        index=block.index,
        number=block.index + 1,
        summary=html.escape(summary),
        messages=messages_html,
    )


def render_stats_cards(stats: Stats) -> str:
    """Верхние карточки со счётчиками, включая USER / HALDI."""

    cards = [
        ("blocks", "Блок{0}".format("ов" if stats.blocks % 10 == 0 and stats.blocks != 0 else ""), stats.blocks),
        ("total", "Сообщений всего", stats.messages),
        ("user", "USER", stats.user),
        ("haldi", "HALDI", stats.haldi),
        ("other", "Прочее", stats.other),
        ("files", "Файлов", stats.files),
        ("chars", "Символов", stats.chars),
    ]
    rendered: List[str] = []
    for css_class, label, value in cards:
        rendered.append(
            '<div class="card card--{css}">'
            '<span class="card__value">{value}</span>'
            '<span class="card__label">{label}</span>'
            "</div>".format(css=css_class, value=value, label=label)
        )
    if stats.first_ts or stats.last_ts:
        rendered.append(
            '<div class="card card--range">'
            '<span class="card__value card__value--small">{first} &rarr; {last}</span>'
            '<span class="card__label">Диапазон времени</span>'
            "</div>".format(first=html.escape(stats.first_ts), last=html.escape(stats.last_ts))
        )
    return "".join(rendered)


def render_blocks(blocks: Sequence[Block]) -> str:
    """Все блоков отчёта."""

    return "".join(render_block(block) for block in blocks)


# ------------------------------- CSS -------------------------------- #

CSS_TEMPLATE = """
*,*::before,*::after{box-sizing:border-box}
html,body{margin:0;padding:0}
body{
  font-family:"Segoe UI",system-ui,-apple-system,"Helvetica Neue",Arial,sans-serif;
  background:radial-gradient(1200px 600px at 15% -10%,#1b2a4a 0%,#0d1220 45%,#080b14 100%);
  color:#e7edf7;min-height:100vh;line-height:1.5;
}
a{color:#7fd1ff;text-decoration:none}
.wrap{max-width:1280px;margin:0 auto;padding:32px 24px 64px}
.hero{display:flex;flex-wrap:wrap;gap:20px;align-items:flex-end;justify-content:space-between;margin-bottom:28px}
.hero__title{font-size:34px;font-weight:700;letter-spacing:-.5px;margin:0;
  background:linear-gradient(90deg,#8ee1ff,#b7a6ff 55%,#ffd58a);-webkit-background-clip:text;background-clip:text;color:transparent}
.hero__sub{margin:6px 0 0;color:#8f9cb4;font-size:14px}
.hero__badge{display:inline-flex;align-items:center;gap:8px;padding:8px 14px;border-radius:999px;
  background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.12);font-size:13px;color:#c8d4ea}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:16px;margin-bottom:28px}
.card{position:relative;display:flex;flex-direction:column;gap:6px;padding:18px 20px;border-radius:18px;overflow:hidden;
  background:linear-gradient(145deg,rgba(255,255,255,.09),rgba(255,255,255,.03));border:1px solid rgba(255,255,255,.1);
  box-shadow:0 18px 40px -24px rgba(0,0,0,.7)}
.card::after{content:"";position:absolute;inset:auto -30% -60% auto;width:180px;height:180px;border-radius:50%;filter:blur(2px);opacity:.35}
.card__value{font-size:28px;font-weight:700;letter-spacing:-.5px}
.card__value--small{font-size:16px;font-family:"Consolas","Courier New",monospace}
.card__label{color:#93a1bb;font-size:13px;text-transform:uppercase;letter-spacing:.08em}
.card--blocks::after{background:#4f7cff}.card--total::after{background:#2fd6a1}
.card--user::after{background:#ffb45c}.card--haldi::after{background:#3ddbd9}
.card--other::after{background:#8b8fa8}.card--files::after{background:#c07bff}
.card--chars::after{background:#ff7ba6}.card--range::after{background:#5fd0ff}
.toolbar{position:sticky;top:0;z-index:20;display:flex;flex-wrap:wrap;gap:12px;align-items:center;
  padding:14px 18px;margin-bottom:24px;border-radius:16px;
  background:rgba(13,18,32,.85);border:1px solid rgba(255,255,255,.1);backdrop-filter:blur(8px)}
.toolbar__group{display:flex;gap:8px;flex-wrap:wrap}
.btn{cursor:pointer;font:inherit;font-size:13px;padding:9px 14px;border-radius:10px;color:#d7e1f5;
  background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.12);transition:.18s}
.btn:hover{background:rgba(255,255,255,.12)}
.btn.is-active{color:#0d1220;background:linear-gradient(90deg,#8ee1ff,#b7a6ff);border-color:transparent;font-weight:600}
.search{flex:1;min-width:220px;padding:10px 14px;border-radius:10px;color:#e7edf7;font:inherit;
  background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.12)}
.search:focus{outline:none;border-color:#8ee1ff;box-shadow:0 0 0 3px rgba(142,225,255,.18)}
.counter{color:#93a1bb;font-size:13px;white-space:nowrap}
.block{margin-bottom:26px;border-radius:20px;background:linear-gradient(160deg,rgba(255,255,255,.07),rgba(255,255,255,.02));
  border:1px solid rgba(255,255,255,.1);box-shadow:0 24px 60px -34px rgba(0,0,0,.8);overflow:hidden}
.block__head{display:flex;flex-wrap:wrap;gap:12px;align-items:center;justify-content:space-between;
  padding:14px 20px;background:rgba(255,255,255,.04);border-bottom:1px solid rgba(255,255,255,.08)}
.block__no{font-family:"Consolas","Courier New",monospace;font-size:13px;color:#8ee1ff}
.block__summary{color:#93a1bb;font-size:12px;letter-spacing:.04em}
.msg{padding:16px 20px;border-bottom:1px dashed rgba(255,255,255,.08)}
.msg:last-child{border-bottom:none}
.msg__head{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin-bottom:10px}
.msg__role{font-size:12px;font-weight:700;letter-spacing:.06em;padding:4px 10px;border-radius:999px}
.msg--user .msg__role{color:#ffb45c;background:rgba(255,180,92,.14);border:1px solid rgba(255,180,92,.3)}
.msg--haldi .msg__role{color:#3ddbd9;background:rgba(61,219,217,.14);border:1px solid rgba(61,219,217,.3)}
.msg--other .msg__role,.msg:not([class*=--]) .msg__role{color:#c8d4ea;background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.16)}
.msg__meta{font-size:12px;color:#93a1bb;font-family:"Consolas","Courier New",monospace}
.msg__ts{margin-left:auto;font-size:12px;color:#7f8ca6;font-family:"Consolas","Courier New",monospace}
.msg__body{margin:0;padding:14px 16px;white-space:pre-wrap;word-break:break-word;overflow-x:auto;
  font-family:"Consolas","Courier New",monospace;font-size:13.5px;line-height:1.55;color:#dbe4f5;
  background:rgba(0,0,0,.28);border-radius:12px;border:1px solid rgba(255,255,255,.06)}
.is-hidden{display:none}
.empty{padding:40px;text-align:center;color:#93a1bb}
.footer{margin-top:36px;text-align:center;color:#7f8ca6;font-size:12.5px}
@media (max-width:720px){.hero__title{font-size:26px}.card__value{font-size:24px}}
"""


# ------------------------------- JS --------------------------------- #

JS_TEMPLATE = """
(function () {
  "use strict";
  var state = { filter: "ALL", query: "" };
  var blocks = Array.prototype.slice.call(document.querySelectorAll("[data-block]"));
  var buttons = Array.prototype.slice.call(document.querySelectorAll("[data-filter]"));
  var search = document.getElementById("search");
  var counter = document.getElementById("counter");

  function normalize(value) {
    return String(value || "").trim().toLowerCase();
  }

  function apply() {
    var visibleBlocks = 0;
    var visibleMessages = 0;
    blocks.forEach(function (block) {
      var messages = Array.prototype.slice.call(block.querySelectorAll("[data-role]"));
      var shown = 0;
      messages.forEach(function (message) {
        var roleOk = state.filter === "ALL" || message.getAttribute("data-role") === state.filter;
        var textOk = !state.query || normalize(message.textContent).indexOf(state.query) !== -1;
        var ok = roleOk && textOk;
        message.classList.toggle("is-hidden", !ok);
        if (ok) { shown += 1; visibleMessages += 1; }
      });
      var blockOk = shown > 0;
      block.classList.toggle("is-hidden", !blockOk);
      if (blockOk) { visibleBlocks += 1; }
    });
    counter.textContent = "показано " + visibleMessages + " сообщ. в " + visibleBlocks + " блоках";
  }

  buttons.forEach(function (button) {
    button.addEventListener("click", function () {
      state.filter = button.getAttribute("data-filter");
      buttons.forEach(function (other) {
        other.classList.toggle("is-active", other === button);
      });
      apply();
    });
  });

  if (search) {
    search.addEventListener("input", function () {
      state.query = normalize(search.value);
      apply();
    });
  }

  var reset = document.getElementById("reset");
  if (reset) {
    reset.addEventListener("click", function () {
      state.filter = "ALL";
      state.query = "";
      search.value = "";
      buttons.forEach(function (other) {
        other.classList.toggle("is-active", other.getAttribute("data-filter") === "ALL");
      });
      apply();
    });
  }

  document.addEventListener("keydown", function (event) {
    if (event.key === "/" && document.activeElement !== search) {
      event.preventDefault();
      search.focus();
    }
  });

  apply();
})();
"""


# --------------------------- HTML-шаблон ---------------------------- #

PAGE_TEMPLATE = """<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>{css}</style>
</head>
<body>
<div class="wrap">
  <header class="hero">
    <div>
      <h1 class="hero__title">{title}</h1>
      <p class="hero__sub">{subtitle}</p>
    </div>
    <span class="hero__badge">chat_poc v{version} &middot; {generated}</span>
  </header>

  <section class="cards">
{stats_cards}
  </section>

  <section class="toolbar">
    <div class="toolbar__group">
      <button type="button" class="btn is-active" data-filter="ALL">Все</button>
      <button type="button" class="btn" data-filter="USER">USER</button>
      <button type="button" class="btn" data-filter="HALDI">HALDI</button>
      <button type="button" class="btn" id="reset">Сброс</button>
    </div>
    <input id="search" class="search" type="text" placeholder="Поиск по тексту сообщений (клавиша /)">
    <span id="counter" class="counter"></span>
  </section>

  <main>
{blocks_html}
  </main>

  <footer class="footer">Сгенерировано {generated} &middot; источник: {source}</footer>
</div>
<script>{js}</script>
</body>
</html>
"""


def render_page(blocks: Sequence[Block], stats: Stats, source_label: str) -> str:
    """Собирает HTML-страницу через PAGE_TEMPLATE.format(...) — без склейки f-строк."""

    if not blocks:
        body = '<div class="empty">В источниках не найдено ни одного блока ====.</div>'
    else:
        body = render_blocks(blocks)

    return PAGE_TEMPLATE.format(
        title="chat_poc — разбор логов HALDI",
        subtitle=source_label,
        version=VERSION,
        generated=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        stats_cards=render_stats_cards(stats),
        blocks_html=body,
        source=html.escape(source_label),
        css=CSS_TEMPLATE,
        js=JS_TEMPLATE,
    )


# ------------------------------------------------------------------ #
# CLI
# ------------------------------------------------------------------ #

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="POC-разбор логов чата HALDI в HTML-отчёт (USER / HALDI)."
    )
    parser.add_argument("--src", default=DEFAULT_SRC_DIR, help="Папка или файл лога.")
    parser.add_argument("--out", default="", help="Имя выходного HTML (по умолчанию chat_poc_report.html).")
    parser.add_argument("--limit", type=int, default=0, help="Максимум блоков в отчёте (0 = все).")
    parser.add_argument("--open", action="store_true", dest="open_browser", help="Открыть отчёт в браузере.")
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_parser().parse_args(argv)

    src = Path(args.src).expanduser()
    if not src.exists():
        print("[chat_poc] источник не найден: {0}".format(src))
        return 2

    sources = collect_sources(src)
    if not sources:
        print("[chat_poc] в папке нет файлов *.log / *.txt")
        return 2

    blocks, stats = build_blocks(sources, args.limit)
    out_path = Path(args.out or DEFAULT_OUT_NAME).expanduser()
    if not out_path.parent.exists():
        out_path.parent.mkdir(parents=True, exist_ok=True)

    page = render_page(blocks, stats, str(src))
    out_path.write_text(page, encoding="utf-8")

    print("[chat_poc] файлов: {0}".format(stats.files))
    print("[chat_poc] блоков: {0}".format(stats.blocks))
    print("[chat_poc] сообщений: {0} (USER={1}, HALDI={2}, OTHER={3})".format(
        stats.messages, stats.user, stats.haldi, stats.other
    ))
    print("[chat_poc] отчёт: {0}".format(out_path))

    if args.open_browser:
        try:
            webbrowser.open(out_path.resolve().as_uri())
        except Exception:
            os.startfile(str(out_path.resolve()))  # type: ignore[attr-defined]
    return 0


if __name__ == "__main__":
    sys.exit(main())
