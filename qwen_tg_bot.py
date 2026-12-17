import sys as _u8_sys
if hasattr(_u8_sys.stdout, 'reconfigure'):
    _u8_sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if hasattr(_u8_sys.stderr, 'reconfigure'):
    _u8_sys.stderr.reconfigure(encoding='utf-8', errors='replace')
import html, re, shutil, tempfile, time
import ctypes, datetime, json, os, subprocess, sys
import telebot

# --- _H_DIAG_TEST_HOOK ---
import sys as _dsys
if r'D:\Projects\ai-sandbox' not in _dsys.path: _dsys.path.insert(0, r'D:\Projects\ai-sandbox')
import bot_health_diag as _bdiag
_bdiag.install_telebot_test_hook('QwenDeploy', 'D:\\Projects\\ai-sandbox-deploy\\logs', check_vision=False, allowed_ids={6142991565})
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
from dotenv import load_dotenv
from openai import OpenAI

sys.stdout.reconfigure(encoding="utf-8")
PROJECT_DIR = r"D:\Projects\ai-sandbox-deploy"
LOG_DIR = os.path.join(PROJECT_DIR, "logs")
os.makedirs(LOG_DIR, exist_ok=True)
load_dotenv(os.path.join(PROJECT_DIR, ".env"))

BOT_TOKEN = os.getenv("TG_BOT_TOKEN")
ALLOWED_ID = int(os.getenv("ALLOWED_CHAT_ID", "0"))
bot = telebot.TeleBot(BOT_TOKEN)
client = OpenAI(base_url="http://localhost:1234/v1", api_key="lm-studio")
pending_actions = {}
stats = {"active": 0, "reqs": 0}

def set_title():
    t = f"QwenDeploy | Active: {stats['active']} | Reqs: {stats['reqs']}"
    ctypes.windll.kernel32.SetConsoleTitleW(t)

def log(msg):
    ts = datetime.datetime.now().strftime("%H:%M:%S")
    line = f"[{ts}] {msg}"
    print(line, flush=True)
    with open(os.path.join(LOG_DIR, "qwen_deploy.log"), "a", encoding="utf-8") as f:
        f.write(line + "\n")

def user_label(u):
    uname = f"@{u.username}" if getattr(u, "username", None) else "без_ника"
    name = " ".join(filter(None, [getattr(u, "first_name", ""), getattr(u, "last_name", "")])).strip()
    return f"{name} ({uname}, ID: {u.id})"
HALDI_GEN_DIR = r"D:\Projects\ai-sandbox\generated_code"

def scan_projects(sort_by="date"):
    items = []
    if not os.path.isdir(HALDI_GEN_DIR):
        return items
    for name in os.listdir(HALDI_GEN_DIR):
        if name in ("_backups", "__pycache__") or name.startswith("."):
            continue
        src_dir = os.path.join(HALDI_GEN_DIR, name)
        if not os.path.isdir(src_dir):
            continue
        mtimes = [os.path.getmtime(src_dir)]
        fcount = 0
        for fn in os.listdir(src_dir):
            fp = os.path.join(src_dir, fn)
            if os.path.isfile(fp) and fn.endswith((".py", ".html", ".js", ".css", ".json", ".bat")):
                mtimes.append(os.path.getmtime(fp))
                fcount += 1
        h_mt = max(mtimes)
        dst_dir = os.path.join(PROJECT_DIR, "generated_code", name)
        if not os.path.isdir(dst_dir):
            st = "NEW"
        else:
            d_mt = max([os.path.getmtime(dst_dir)] + [os.path.getmtime(os.path.join(dst_dir, f)) for f in os.listdir(dst_dir) if os.path.isfile(os.path.join(dst_dir, f))])
            st = "UPD" if h_mt > d_mt + 1 else "OK"
        items.append({"name": name, "mtime": h_mt, "files": fcount, "status": st})
    if sort_by == "name":
        items.sort(key=lambda x: x["name"].lower())
    else:
        items.sort(key=lambda x: x["mtime"], reverse=True)
    return items

def sync_from_haldi(project="all"):
    if not os.path.isdir(HALDI_GEN_DIR):
        return f"Папка HaldiCode не найдена: {HALDI_GEN_DIR}"
    req = (project or "all").strip()
    targets = [p["name"] for p in scan_projects("date")] if req in ("", "all", "*") else [req]
    updated = []
    for p in targets:
        src_dir = os.path.join(HALDI_GEN_DIR, p)
        if not os.path.isdir(src_dir):
            continue
        dst_gen = os.path.join(PROJECT_DIR, "generated_code", p)
        os.makedirs(dst_gen, exist_ok=True)
        for fn in os.listdir(src_dir):
            sp = os.path.join(src_dir, fn)
            if os.path.isfile(sp) and fn.endswith((".py", ".html", ".js", ".css", ".json", ".bat")):
                dp = os.path.join(dst_gen, fn)
                if not os.path.isfile(dp) or open(sp, "rb").read() != open(dp, "rb").read():
                    shutil.copy2(sp, dp)
                    updated.append(f"{p}/{fn}")
        app_src = os.path.join(src_dir, "app.py")
        if os.path.isfile(app_src):
            stg = os.path.join(PROJECT_DIR, "staging", "chess", "app.py") if p in ("chess_network", "chess_8081") else (
                  os.path.join(PROJECT_DIR, "staging", "cats", "cat_tank_v3", "app.py") if p == "cat_tank_v3" else "")
            if stg and os.path.isdir(os.path.dirname(stg)):
                if not os.path.isfile(stg) or open(app_src, "rb").read() != open(stg, "rb").read():
                    shutil.copy2(app_src, stg)
                    updated.append(os.path.relpath(stg, PROJECT_DIR))
    msg = ("Синхронизировано: " + ", ".join(updated)) if updated else "Новых изменений нет (всё актуально)."
    log("SYNC -> " + msg)
    return msg

def exec_oracle(project="chess_network", do_sync=True):
    proj = (project or "chess_network").strip()
    sync_msg = sync_from_haldi(proj) if do_sync else ""
    log(f"EXEC -> Запуск deploy.bat {proj} для Oracle VPS...")
    olog = os.path.join(LOG_DIR, "oracle_deploy.log")
    env = os.environ.copy(); env["PYTHONUTF8"] = "1"
    try:
        res = subprocess.run(["cmd.exe", "/c", "deploy.bat", proj], cwd=PROJECT_DIR, env=env, capture_output=True, text=True, timeout=180)
        full = f"ExitCode: {res.returncode}\n{res.stdout}\n{res.stderr}".strip()
        open(olog, "w", encoding="utf-8").write(full)
        log(f"DONE -> Oracle deploy ({proj}) завершен, код: {res.returncode}")
        m = re.search(r"https?://[^\s\"'<>]+", full)
        slug = "chess" if proj == "chess_network" else proj.replace("_", "-")
        url = m.group(0) if m else f"http://{slug}.92.5.121.90.nip.io"
        head = f"{sync_msg}\n\n" if sync_msg else ""
        if res.returncode == 0:
            return f"{head}{full[-2200:]}\n\nOracle: {url}\nВсе игры Oracle: http://92.5.121.90"
        return f"{head}{full[-2200:]}\n\nOracle: ОШИБКА (ExitCode {res.returncode}), ссылка не создана."
    except Exception as e:
        log(f"ERR  -> Oracle deploy: {e}")
        return f"Ошибка Oracle deploy: {e}"

def exec_github(commit_msg="Deploy via Qwen TG", do_sync=True):
    sync_msg = sync_from_haldi("all") if do_sync else ""
    log(f"EXEC -> Git push (commit: '{commit_msg}')...")
    status = subprocess.run(["git", "status", "--porcelain"], cwd=PROJECT_DIR, capture_output=True, text=True).stdout
    if any(x in status for x in [".key", ".env", "id_rsa"]):
        return "БЛОКИРОВКА: Обнаружены секреты (.key или .env) в git status."
    logs = [sync_msg] if sync_msg else []
    for cmd in [["git", "add", "."], ["git", "commit", "-m", commit_msg], ["git", "push", "origin", "main"]]:
        r = subprocess.run(cmd, cwd=PROJECT_DIR, capture_output=True, text=True)
        logs.append(f"$ {' '.join(cmd)}\n{r.stdout}{r.stderr}")
        if r.returncode != 0 and "nothing to commit" not in (r.stdout + r.stderr):
            break
    log("DONE -> GitHub push завершен.")
    logs.append("Pages (все игры): https://idirizzo.github.io/ai-sandbox-games/\nGitHub: https://github.com/idirizzo/ai-sandbox-games\nActions: https://github.com/idirizzo/ai-sandbox-games/actions")
    return "\n".join(logs).strip()[-3200:]

def exec_both(project="chess_network", commit_msg=""):
    proj = (project or "chess_network").strip()
    sync_msg = sync_from_haldi(proj)
    ora = exec_oracle(proj, do_sync=False)
    gh = exec_github(commit_msg or f"Deploy {proj}: Oracle + GitHub", do_sync=False)
    out = f"=== 1. SYNC ===\n{sync_msg}\n\n=== 2. ORACLE VPS ===\n{ora[-1600:]}\n\n=== 3. GITHUB ===\n{gh[-1400:]}"
    return out[-3800:]


def exec_restart_bots():
    bat = r"D:\AI\run_remote_restart.bat"
    open(bat, "w", encoding="ascii").write("@echo off\r\nset PYTHONUTF8=1\r\nset PYTHONIOENCODING=utf-8\r\ncd /d D:\\AI\r\npython D:\\AI\\manage_bots.py --restart > D:\\AI\\restart_last.log 2>&1\r\npython D:\\AI\\send_restart_log.py\r\n")
    ps = "$a = @{ CommandLine = 'cmd.exe /c D:\\AI\\run_remote_restart.bat'; CurrentDirectory = 'D:\\AI' }; Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments $a"
    res_wmi = subprocess.run(["powershell.exe", "-NoProfile", "-Command", ps], capture_output=True, text=True)
    log(f"EXEC -> WMI restart: {(res_wmi.stdout or '').strip()} | ERR: {(res_wmi.stderr or '').strip()}")

def get_stack_status():
    import urllib.request
    lines = []
    for name, url in [("LM Studio (1234)", "http://127.0.0.1:1234/v1/models"), ("Vision (1235)", "http://127.0.0.1:1235/v1/models")]:
        try:
            with urllib.request.urlopen(url, timeout=1.5) as r:
                lines.append(f"ONLINE: {name}" if r.status == 200 else f"HTTP {r.status}: {name}")
        except Exception:
            lines.append(f"OFFLINE: {name}")
    ps = "Get-CimInstance Win32_Process | Where-Object { $_.Name -eq 'python.exe' } | Select-Object -ExpandProperty CommandLine"
    out = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True).stdout.lower()
    for bname, script in [("Haldi", "tg_chat_only.py"), ("HaldiCode", "tg_code_bot.py"), ("QwenDeploy", "qwen_tg_bot.py")]:
        lines.append(f"{'RUNNING' if script in out else 'STOPPED'}: {bname}")
    lines.append(f"ASR (Intel iGPU): {asr_engine.device if asr_engine else 'READY (lazy)'}")
    return "\n".join(lines)

TOOLS = [
    {"type": "function", "function": {"name": "list_projects", "description": "Показывает список проектов HaldiCode с кнопками деплоя.", "parameters": {"type": "object", "properties": {"sort_by": {"type": "string", "enum": ["date", "name"]}}, "required": []}}},
    {"type": "function", "function": {"name": "deploy_oracle", "description": "Деплоит или релизит проект на сервер Oracle VPS.", "parameters": {"type": "object", "properties": {"project": {"type": "string"}}, "required": []}}},
    {"type": "function", "function": {"name": "deploy_github", "description": "Коммитит и пушит обновления в GitHub.", "parameters": {"type": "object", "properties": {"commit_msg": {"type": "string"}}, "required": []}}},
    {"type": "function", "function": {"name": "deploy_both", "description": "Деплоит проект сразу на Oracle VPS и в GitHub.", "parameters": {"type": "object", "properties": {"project": {"type": "string"}, "commit_msg": {"type": "string"}}, "required": []}}},
    {"type": "function", "function": {"name": "restart_bots", "description": "Перезапускает всех Telegram-ботов (вызывать только при явном запросе перезапустить ботов).", "parameters": {"type": "object", "properties": {}, "required": []}}},
    {"type": "function", "function": {"name": "run_powershell", "description": "Выполняет команду PowerShell на ПК (после подтверждения кнопкой).", "parameters": {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]}}}
]
from asr_intel import IntelQwenASR
asr_engine = None

def get_asr_engine():
    global asr_engine
    if asr_engine is None:
        asr_engine = IntelQwenASR()
        log(f"INIT -> Qwen3-ASR загружен на устройстве: {asr_engine.device}")
    return asr_engine

@bot.message_handler(func=lambda m: m.chat.id != ALLOWED_ID)
def block_strangers(message):
    log(f"DENY <- Чужой запрос от {user_label(message.from_user)}: {message.text}")
    bot.reply_to(message, "Доступ запрещен.")

@bot.message_handler(commands=["logs"], func=lambda m: m.chat.id == ALLOWED_ID)
def cmd_logs(m):
    s = open(r"D:\AI\restart_last.log", "rb").read().decode("utf-8", "replace") if os.path.isfile(r"D:\AI\restart_last.log") else "Пусто"
    bot.reply_to(m, s[-3800:])

import html, re, sys, time
sys.path.insert(0, r"D:\AI")
import ps_runner
ps_pending = {}
def ask_ps(msg, cmd):
    cmd = (cmd or "").strip()
    if not cmd: return bot.reply_to(msg, "Использование: /ps <команда>")
    pid = f"{msg.message_id}_{int(time.time())%10000}"
    ps_pending[pid] = cmd
    kb = InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("Выполнить PS", callback_data=f"psok:{pid}"), InlineKeyboardButton("Отмена", callback_data=f"psno:{pid}"))
    bot.reply_to(msg, f"PowerShell:\n<pre>{html.escape(cmd[:3500])}</pre>", parse_mode="HTML", reply_markup=kb)

@bot.message_handler(commands=["ps"], func=lambda m: m.chat.id == ALLOWED_ID)
def cmd_ps(m):
    ask_ps(m, re.sub(r"^/ps(?:@\w+)?\s*", "", m.text or "", count=1))

@bot.message_handler(commands=["status"], func=lambda m: m.chat.id == ALLOWED_ID)
def cmd_status(message):
    log(f"CMD  <- {user_label(message.from_user)}: /status")
    bot.reply_to(message, get_stack_status())

@bot.message_handler(commands=["restart"], func=lambda m: m.chat.id == ALLOWED_ID)
def cmd_restart(message):
    log(f"CMD  <- {user_label(message.from_user)}: /restart")
    aid = str(message.message_id)
    pending_actions[aid] = {"fn": "restart_bots", "args": {}}
    kb = InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("Подтвердить перезапуск", callback_data=f"ok:{aid}"),
           InlineKeyboardButton("Отмена", callback_data=f"no:{aid}"))
    bot.reply_to(message, "Перезапустить всех ботов (Haldi, HaldiCode, QwenDeploy) и проверить модели?", reply_markup=kb)

@bot.message_handler(content_types=["voice", "audio"], func=lambda m: m.chat.id == ALLOWED_ID)
def handle_voice_message(message):
    engine = get_asr_engine()
    status_msg = bot.reply_to(message, f"🎙 Распознаю голос на {engine.device}...")
    file_obj = message.voice or message.audio
    tmp_path = None
    try:
        file_info = bot.get_file(file_obj.file_id)
        downloaded_bytes = bot.download_file(file_info.file_path)
        with tempfile.NamedTemporaryFile(delete=False, suffix=".ogg") as tmp:
            tmp.write(downloaded_bytes)
            tmp_path = tmp.name

        recognized_text = engine.transcribe(tmp_path, language=None)
        if not recognized_text:
            bot.edit_message_text("⚠️ Не удалось распознать речь.", message.chat.id, status_msg.message_id)
            return

        bot.edit_message_text(
            f"📝 <b>Распознано:</b>\n{html.escape(recognized_text)}",
            message.chat.id,
            status_msg.message_id,
            parse_mode="HTML",
        )
        # _H_AUDIO_DIAG
        if _bdiag.is_test_trigger(recognized_text) and _bdiag.is_allowed_diag_user(message.from_user.id):
            log(f"TEST -> Голосовая диагностика для OWNER:{message.from_user.id}")
            bot.send_message(message.chat.id, _bdiag.build_diag_report("QwenDeploy", r"D:\Projects\ai-sandbox-deploy\logs", check_vision=False))
            return
        process_qwen_text(message, recognized_text)
    except Exception as e:
        log(f"ERR  -> Ошибка ASR: {e}")
        bot.edit_message_text(f"❌ Ошибка ASR: {html.escape(str(e))}", message.chat.id, status_msg.message_id, parse_mode="HTML")
    finally:
        if tmp_path and os.path.exists(tmp_path):
            os.remove(tmp_path)

@bot.message_handler(func=lambda m: m.chat.id == ALLOWED_ID)
def handle_command(message):
    user_text = (message.text or "").strip()
    if not user_text: return
    process_qwen_text(message, user_text)

def process_qwen_text(message, user_text):
    stats["active"] += 1
    stats["reqs"] += 1
    set_title()
    log(f"IN   <- {user_label(message.from_user)}: {user_text}")
    bot.send_chat_action(message.chat.id, "typing")
    sys_prompt = (
        "Ты DevOps-агент. Выбирай инструмент строго по смыслу запроса (учитывай возможные опечатки голосового ввода): "
        "deploy_github — залить/запушить/задеплоить в GitHub; "
        "deploy_oracle — задеплоить/выкатить релиз на Oracle VPS; "
        "deploy_both — задеплоить сразу на Oracle и GitHub; "
        "list_projects — показать список проектов; "
        "restart_bots — только если явно попросили перезапустить ботов."
    )
    try:
        resp = client.chat.completions.create(
            model="local-model",
            messages=[{"role": "system", "content": sys_prompt}, {"role": "user", "content": user_text}],
            tools=TOOLS, temperature=0.1,
            extra_body={"chat_template_kwargs": {"enable_thinking": False}}
        )
        msg = resp.choices[0].message
        if msg.tool_calls:
            tc = msg.tool_calls[0]
            fn, args = tc.function.name, json.loads(tc.function.arguments or "{}")
            if fn == "list_projects":
                text, kb = build_projects_view(args.get("sort_by", "date"))
                bot.reply_to(message, text, reply_markup=kb)
                return
            if fn == "run_powershell":
                ask_ps(message, str(args.get("command") or ""))
                return
            if fn == "deploy_github":
                args.setdefault("commit_msg", "Update via QwenDeploy")
                desc = f"GitHub (commit: {args['commit_msg']})"
            elif fn == "deploy_oracle":
                desc = f"Oracle VPS: {args.get('project', 'chess_network')}"
            elif fn == "deploy_both":
                desc = f"Oracle + GitHub: {args.get('project', 'chess_network')}"
            elif fn == "restart_bots":
                desc = "Перезапуск всех ботов"
            else:
                bot.reply_to(message, f"Неизвестное действие: {fn}")
                return
            aid = str(message.message_id)
            pending_actions[aid] = {"fn": fn, "args": args}
            kb = InlineKeyboardMarkup()
            kb.add(InlineKeyboardButton("Подтвердить деплой", callback_data=f"ok:{aid}"),
                   InlineKeyboardButton("Отмена", callback_data=f"no:{aid}"))
            log(f"TOOL -> Qwen предложила: {desc} (ожидаю кнопку)")
            bot.reply_to(message, f"Qwen подготовила действие:\n<b>{desc}</b>\nЗапускаем?", parse_mode="HTML", reply_markup=kb)
        else:
            reply_text = (msg.content or "").strip()
            log(f"OUT  -> Qwen: {reply_text}")
            bot.reply_to(message, reply_text)
    except Exception as e:
        log(f"ERR  -> Ошибка LM Studio: {e}")
        bot.reply_to(message, f"Ошибка LM Studio (порт 1234):\n{e}")
    finally:
        stats["active"] = max(0, stats["active"] - 1)
        set_title()

def build_projects_view(sort_by="date"):
    items = scan_projects(sort_by)
    if not items:
        return "Проекты в папке HaldiCode не найдены.", InlineKeyboardMarkup()
    title = "по дате обновления" if sort_by != "name" else "по названию"
    lines = [f"📂 Проекты HaldiCode ({title}):\n"]
    kb = InlineKeyboardMarkup()
    for p in items[:8]:
        dt = time.strftime("%d.%m %H:%M", time.localtime(p["mtime"]))
        lines.append(f"• {p['name']} [{p['status']}] — {dt} ({p['files']} ф.)")
        nm = p["name"][:42]
        kb.row(
            InlineKeyboardButton(f"🚀 {nm} (Both)", callback_data=f"pick:both:{nm}"),
            InlineKeyboardButton(f"☁️ Oracle", callback_data=f"pick:oracle:{nm}")
        )
    toggle_to = "name" if sort_by != "name" else "date"
    toggle_lbl = "🔤 Сорт: по имени" if toggle_to == "name" else "🕒 Сорт: по дате"
    kb.row(
        InlineKeyboardButton(toggle_lbl, callback_data=f"sort:{toggle_to}"),
        InlineKeyboardButton("🔄 Sync все", callback_data="pick:sync:all")
    )
    return "\n".join(lines), kb

@bot.message_handler(commands=["projects"], func=lambda m: m.chat.id == ALLOWED_ID)
def cmd_projects(message):
    arg = "name" if "name" in (message.text or "").lower() or "им" in (message.text or "").lower() else "date"
    log(f"CMD  <- {user_label(message.from_user)}: /projects ({arg})")
    text, kb = build_projects_view(arg)
    bot.reply_to(message, text, reply_markup=kb)

@bot.callback_query_handler(func=lambda c: c.message.chat.id == ALLOWED_ID and c.data.startswith(("psok:", "psno:")))
def handle_ps_cb(c):
    act, pid = c.data.split(":", 1)
    bot.answer_callback_query(c.id)
    cmd = ps_pending.pop(pid, None)
    if act == "psno" or not cmd:
        return bot.edit_message_text("Отменено." if act == "psno" else "Команда устарела.", c.message.chat.id, c.message.message_id)
    bot.edit_message_text("Выполняю PowerShell...", c.message.chat.id, c.message.message_id)
    rc, out = ps_runner.run_ps(cmd)
    ps_runner.send_ps(bot, c.message.chat.id, rc, out)

@bot.callback_query_handler(func=lambda c: c.message.chat.id == ALLOWED_ID and c.data.startswith(("sort:", "pick:")))
def handle_project_picker(call):
    parts = call.data.split(":", 2)
    if parts[0] == "sort":
        text, kb = build_projects_view(parts[1])
        bot.edit_message_text(text, call.message.chat.id, call.message.message_id, reply_markup=kb)
        bot.answer_callback_query(call.id)
        return
    _, mode, proj = parts
    bot.answer_callback_query(call.id)
    if mode == "sync":
        bot.send_message(call.message.chat.id, sync_from_haldi("all"))
        return
    aid = f"{call.message.message_id}_{int(time.time()) % 10000}"
    fn = "deploy_both" if mode == "both" else "deploy_oracle"
    lbl = f"Oracle + GitHub ({proj})" if mode == "both" else f"Oracle VPS ({proj})"
    pending_actions[aid] = {"fn": fn, "args": {"project": proj}}
    kb = InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("Подтвердить деплой", callback_data=f"ok:{aid}"),
           InlineKeyboardButton("Отмена", callback_data=f"no:{aid}"))
    bot.send_message(call.message.chat.id, f"Выбран проект: {lbl}\nПодтверждаешь запуск?", reply_markup=kb)

@bot.callback_query_handler(func=lambda call: call.from_user.id == ALLOWED_ID)
def handle_callback(call):
    mode, aid = call.data.split(":", 1)
    action = pending_actions.pop(aid, None)
    if not action:
        bot.edit_message_text("Запрос устарел.", call.message.chat.id, call.message.message_id)
        return
    if mode == "no":
        log(f"BTN  <- {user_label(call.from_user)} нажал ОТМЕНА")
        bot.edit_message_text("Деплой отменен.", call.message.chat.id, call.message.message_id)
        return
    log(f"BTN  <- {user_label(call.from_user)} нажал ПОДТВЕРДИТЬ ({action['fn']})")
    if action["fn"] == "restart_bots":
        bot.edit_message_text("Запускаю перезапуск всех ботов, подожди ~10 сек...", call.message.chat.id, call.message.message_id)
        exec_restart_bots()
        return
    bot.edit_message_text("Выполняю деплой, подожди...", call.message.chat.id, call.message.message_id)
    fn_name = action["fn"]
    kw = action.get("args") or {}
    if fn_name == "deploy_both":
        res = exec_both(**kw)
    elif fn_name == "deploy_oracle":
        res = exec_oracle(**kw)
    else:
        res = exec_github(**kw)
    safe_res = html.escape(str(res)[-3800:])
    bot.send_message(call.message.chat.id, f"<pre>{safe_res}</pre>", parse_mode="HTML")

if __name__ == "__main__":
    set_title()
    try:
        me = bot.get_me()
        bot_info = f"@{me.username} (ID: {me.id})"
    except Exception:
        bot_info = "Offline/Unknown"
    print("=" * 60)
    print(f"QwenDeploy Bot | {bot_info} | Port: 1234")
    print(f"Work Dir   : {PROJECT_DIR}")
    print(f"Logs Dir   : {LOG_DIR}")
    print(f"Allowed ID : {ALLOWED_ID}")
    print("Audio ASR  : READY (lazy -> GPU.0/CPU)")
    print("=" * 60, flush=True)
    log("Telegram-бот QwenDeploy запущен и ждет команд...")
    import sys as _s; _s.path.insert(0, r"D:\AI"); import deploy_menu_addon; deploy_menu_addon.install(globals()); import deploy_dates_addon; deploy_dates_addon.install(globals())
    bot.infinity_polling(skip_pending=True)
