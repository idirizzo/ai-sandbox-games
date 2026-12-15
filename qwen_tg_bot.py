import ctypes, datetime, json, os, subprocess, sys
import telebot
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
def exec_oracle():
    log("EXEC -> Запуск deploy.bat для Oracle VPS...")
    olog = os.path.join(LOG_DIR, "oracle_deploy.log")
    try:
        res = subprocess.run(["cmd.exe", "/c", "deploy.bat"], cwd=PROJECT_DIR, capture_output=True, text=True, timeout=120)
        full = f"ExitCode: {res.returncode}\n--- STDOUT ---\n{res.stdout}\n--- STDERR ---\n{res.stderr}".strip()
        open(olog, "w", encoding="utf-8").write(full)
        log(f"DONE -> Oracle deploy завершен (код: {res.returncode})")
        short = full[-3000:] if len(full) > 3000 else full
        return f"{short}\n\nЛог сохранён: logs\\oracle_deploy.log"
    except subprocess.TimeoutExpired:
        msg = "TIMEOUT: deploy.bat выполнялся дольше 120 сек (возможно завис SSH или ожидание ввода)."
        open(olog, "w", encoding="utf-8").write(msg)
        log("ERR  -> " + msg)
        return msg
    except Exception as e:
        msg = f"ERR запуска deploy.bat: {e}"
        open(olog, "w", encoding="utf-8").write(msg)
        log("ERR  -> " + msg)
        return msg

def exec_github(commit_msg="Deploy via Qwen TG"):
    log(f"EXEC -> Проверка git status перед push (commit: '{commit_msg}')...")
    status = subprocess.run(["git", "status", "--porcelain"], cwd=PROJECT_DIR, capture_output=True, text=True).stdout
    if any(x in status for x in [".key", ".env", "id_rsa"]):
        log("BLOCK -> Обнаружены секреты (.key или .env) в git status! Пуш отменен.")
        return "БЛОКИРОВКА: Обнаружены секреты (.key или .env) в git status. Отправка отменена."
    logs = []
    for cmd in [["git", "add", "."], ["git", "commit", "-m", commit_msg], ["git", "push", "origin", "main"]]:
        r = subprocess.run(cmd, cwd=PROJECT_DIR, capture_output=True, text=True)
        logs.append(f"$ {' '.join(cmd)}\n{r.stdout}{r.stderr}")
        if r.returncode != 0 and "nothing to commit" not in (r.stdout + r.stderr):
            break
    log("DONE -> GitHub push завершен.")
    out = "\n".join(logs).strip()
    return out[-3500:] if len(out) > 3500 else out

def exec_restart_bots():
    bat = r"D:\AI\run_remote_restart.bat"
    open(bat, "w").write("@echo off\r\nset PYTHONUTF8=1\r\ncd /d D:\\AI\r\npython D:\\AI\\manage_bots.py --restart > D:\\AI\\restart_last.log 2>&1\r\npython D:\\AI\\send_restart_log.py\r\n")
    ps = "$a = @{ CommandLine = 'cmd.exe /c D:\\AI\\run_remote_restart.bat'; CurrentDirectory = 'D:\\AI' }; Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments $a"
    subprocess.run(["powershell.exe", "-NoProfile", "-Command", ps], capture_output=True)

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
    return "\n".join(lines)

TOOLS = [
    {"type": "function", "function": {"name": "deploy_oracle", "description": "Запускает deploy.bat для упаковки и деплоя проекта на сервер Oracle VPS."}},
    {"type": "function", "function": {"name": "deploy_github", "description": "Делает git add, commit и push в main для запуска GitHub Actions.", "parameters": {"type": "object", "properties": {"commit_msg": {"type": "string"}}, "required": ["commit_msg"]}}},
    {"type": "function", "function": {"name": "restart_bots", "description": "Перезапускает всех Telegram-ботов (Haldi, HaldiCode, QwenDeploy) и проверяет LM Studio и Vision."}}
]
@bot.message_handler(func=lambda m: m.chat.id != ALLOWED_ID)
def block_strangers(message):
    log(f"DENY <- Чужой запрос от {user_label(message.from_user)}: {message.text}")
    bot.reply_to(message, "Доступ запрещен.")

@bot.message_handler(commands=["logs"], func=lambda m: m.chat.id == ALLOWED_ID)
def cmd_logs(m):
    s = open(r"D:\AI\restart_last.log", "rb").read().decode("utf-8", "replace") if os.path.isfile(r"D:\AI\restart_last.log") else "Пусто"
    bot.reply_to(m, s[-3800:])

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

@bot.message_handler(func=lambda m: m.chat.id == ALLOWED_ID)
def handle_command(message):
    user_text = (message.text or "").strip()
    if not user_text: return
    stats["active"] += 1
    stats["reqs"] += 1
    set_title()
    log(f"IN   <- {user_label(message.from_user)}: {user_text}")
    bot.send_chat_action(message.chat.id, "typing")
    sys_prompt = "Ты DevOps-агент проекта D:\\Projects\\ai-sandbox-deploy. По команде вызывай deploy_oracle, deploy_github или restart_bots."
    try:
        resp = client.chat.completions.create(
            model="local-model",
            messages=[{"role": "system", "content": sys_prompt}, {"role": "user", "content": user_text}],
            tools=TOOLS, temperature=0.1
        )
        msg = resp.choices[0].message
        if msg.tool_calls:
            tc = msg.tool_calls[0]
            fn, args = tc.function.name, json.loads(tc.function.arguments or "{}")
            aid = str(message.message_id)
            pending_actions[aid] = {"fn": fn, "args": args}
            kb = InlineKeyboardMarkup()
            kb.add(InlineKeyboardButton("Подтвердить деплой", callback_data=f"ok:{aid}"),
                   InlineKeyboardButton("Отмена", callback_data=f"no:{aid}"))
            desc = "Oracle VPS (deploy.bat)" if fn == "deploy_oracle" else (f"GitHub (commit: {args.get('commit_msg')})" if fn == "deploy_github" else "Перезапуск всех ботов (restart_all_bots.bat)")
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
    res = exec_oracle() if action["fn"] == "deploy_oracle" else exec_github(**action["args"])
    bot.send_message(call.message.chat.id, f"<pre>{res}</pre>", parse_mode="HTML")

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
    print("=" * 60, flush=True)
    log("Telegram-бот QwenDeploy запущен и ждет команд...")
    bot.infinity_polling(skip_pending=True)
