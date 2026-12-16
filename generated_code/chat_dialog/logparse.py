# -*- coding: utf-8 -*-
"""Разбор логов чата на диалоговые сообщения + сбор изображений.

Правила разбора:
  * строка с маркером роли (USER:/BOT:/ASSISTANT:/SYSTEM:) -> начало нового сообщения;
  * строка без маркера -> продолжение предыдущего сообщения (многострочный ответ бота);
  * если маркеров нет вообще -> весь файл показывается одним сообщением + флаг no_roles.
"""
import re
from pathlib import Path

LOG_EXTS = {".log", ".txt", ".md", ".json"}
IMG_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp"}
MAX_CHARS = 200_000
MAX_IMAGES = 500

ROLE_WORDS = {
    "user": ("user", "client", "me", "from_user", "sender", "пользователь", "юзер"),
    "bot": ("bot", "assistant", "agent", "model", "reply", "ответ", "бот", "ассистент"),
    "system": ("system", "status", "info", "debug", "log", "система", "статус"),
}

ROLE_RE = re.compile(
    r"^\s*(?:\[[^\]]*\]\s*)?(?:(?:->|→|>>|»)\s*)?"
    r"(?:([A-Za-zА-Яа-яЁё][A-Za-zА-Яа-яЁё\-_ ]{0,24})\s*[:#)]|\[([^\]]{1,30})\])"
    r"\s*(.*)$",
)

PHONE_RE = re.compile(r"(?:\+?7[\s()-]*\d{3}[\s()-]*\d{2}[\s()-]*\d{2}|\+?\d{3}[\s()-]*\d{3}[\s()-]*\d{4})")
ID_RE = re.compile(r"(?:user_id|chat_id|\bid\b)\s*[:=#]?\s*(\S+)", re.IGNORECASE)
DATE_RE = re.compile(r"\b\d{2}[./-]\d{2}[./-]\d{4}(?:[ T]?\d{1,2}:\d{2}(?::\d{2})?)?")
META_HINT_RE = re.compile(r"(?:телефон|phone|\btel\b|@username|дата|время|статус)", re.IGNORECASE)


def _normalize(word):
    return re.sub(r"[^a-zа-яё]+", "", word.lower())


def detect_role(line):
    """Возвращает (role, rest) или None. rest - строка после маркера роли."""
    m = ROLE_RE.match(line or "")
    if not m:
        return None
    word = (m.group(1) or m.group(2) or "").strip()
    if not word:
        return None
    norm = _normalize(word)
    if len(norm) < 3:
        return None
    for role, words in ROLE_WORDS.items():
        for w in words:
            wn = _normalize(w)
            if wn and (norm == wn or wn in norm):
                return role, m.group(3) or ""
    return None


def is_meta_line(line):
    t = (line or "").strip()
    if not t or len(t) > 60:
        return False
    if re.match(r"^[-•│+*]", t):
        return True
    if PHONE_RE.search(t) or ID_RE.search(t) or DATE_RE.search(t):
        return True
    return bool(META_HINT_RE.search(t))


def extract_meta(text):
    out = {}
    phone = PHONE_RE.search(text or "")
    if phone:
        out["phone"] = phone.group(0).strip()
    idm = ID_RE.search(text or "")
    if idm:
        out["id"] = idm.group(1).strip()
    datem = DATE_RE.search(text or "")
    if datem:
        out["date"] = datem.group(0).strip()
    return out


def _new_message(role):
    return {"role": role, "blocks": [], "meta": {}}


def _append_line(msg, line):
    kind = "meta" if is_meta_line(line) else "body"
    msg["blocks"].append({"kind": kind, "text": (line or "").rstrip()})
    for key, value in extract_meta(line).items():
        msg["meta"].setdefault(key, value)


def parse_log(text):
    """Текст лога -> структура диалога для клиента."""
    raw = (text or "").replace("\r\n", "\n").replace("\r", "\n")
    lines = [ln for ln in raw.split("\n") if ln.strip() != ""]

    roles_found = False
    messages = []
    for line in lines:
        found = detect_role(line)
        role = None
        rest = ""
        if found:
            role, rest = found
            roles_found = True
        if role is None:
            if messages:
                _append_line(messages[-1], line)
            else:
                msg = _new_message("system")
                _append_line(msg, line)
                messages.append(msg)
            continue
        msg = _new_message(role)
        messages.append(msg)
        _append_line(msg, rest if rest.strip() else "")

    if not roles_found:
        single = _new_message("user")
        for line in lines:
            _append_line(single, line)
        return {
            "roles_detected": False,
            "message_count": 1,
            "messages": [single],
        }

    for index, msg in enumerate(messages, start=1):
        msg["no"] = index
    return {
        "roles_detected": True,
        "message_count": len(messages),
        "messages": messages,
    }


def collect_images(base_dirs, extra_dirs=()):
    """Собирает картинки из базовых и дополнительных папок, дедупликация по пути."""
    roots = [Path(d) for d in list(extra_dirs) + list(base_dirs)]
    seen = set()
    out = []
    for root in roots:
        if not root.exists():
            continue
        label = str(root).rstrip("\\/")
        try:
            files = sorted(
                (p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in IMG_EXTS),
                key=lambda p: (p.stat().st_mtime, p.name),
                reverse=True,
            )
        except OSError:
            continue
        for path in files:
            try:
                resolved = path.resolve()
                key = str(resolved).lower()
                if key in seen:
                    continue
                seen.add(key)
                st = path.stat()
                out.append({
                    "name": path.name,
                    "size": st.st_size,
                    "mtime": int(st.st_mtime),
                    "group": label,
                    "path": str(resolved),
                })
            except OSError:
                continue
    out.sort(key=lambda item: (item["mtime"], item["name"]), reverse=True)
    return out[:MAX_IMAGES]


def read_log_text(path):
    size = Path(path).stat().st_size
    raw = Path(path).read_bytes()[-MAX_CHARS:]
    return raw.decode("utf-8", errors="replace"), size > MAX_CHARS
