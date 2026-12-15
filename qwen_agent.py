import os, json, subprocess
from openai import OpenAI

PROJECT_DIR = r"D:\Projects\ai-sandbox-deploy"
client = OpenAI(base_url="http://localhost:1234/v1", api_key="lm-studio")

def run_oracle_deploy():
    confirm = input("\n[ПОДТВЕРЖДЕНИЕ] Запустить deploy.bat на Oracle VPS? (y/n): ").strip().lower()
    if confirm != "y":
        return "Деплой на Oracle отменен пользователем."
    res = subprocess.run(["cmd.exe", "/c", "deploy.bat"], cwd=PROJECT_DIR, capture_output=True, text=True)
    return f"Код выхода: {res.returncode}\n{res.stdout}\n{res.stderr}"

def run_github_deploy(commit_msg="Deploy via Qwen"):
    status = subprocess.run(["git", "status", "--porcelain"], cwd=PROJECT_DIR, capture_output=True, text=True).stdout
    if any(x in status for x in [".key", ".env", "id_rsa"]):
        return "БЛОКИРОВКА: Обнаружены секреты (.key или .env) в индексе Git. Отправка отменена."
    confirm = input(f"\n[ПОДТВЕРЖДЕНИЕ] Запушить в GitHub (commit: '{commit_msg}')? (y/n): ").strip().lower()
    if confirm != "y":
        return "Отправка на GitHub отменена пользователем."
    out = []
    for cmd in [["git", "add", "."], ["git", "commit", "-m", commit_msg], ["git", "push", "origin", "main"]]:
        r = subprocess.run(cmd, cwd=PROJECT_DIR, capture_output=True, text=True)
        out.append(f"$ {' '.join(cmd)}\n{r.stdout}{r.stderr}")
        if r.returncode != 0 and "nothing to commit" not in (r.stdout + r.stderr):
            break
    return "\n".join(out)

TOOLS = [
    {"type": "function", "function": {"name": "deploy_oracle", "description": "Запускает deploy.bat для упаковки и деплоя проекта в Docker на Oracle VPS."}},
    {"type": "function", "function": {"name": "deploy_github", "description": "Делает git add, commit и push в main для запуска GitHub Actions.", "parameters": {"type": "object", "properties": {"commit_msg": {"type": "string"}}, "required": ["commit_msg"]}}}
]

def main():
    print("=== Qwen DevOps Агент запущен (выход: exit) ===")
    sys_prompt = "Ты DevOps-агент проекта D:\\Projects\\ai-sandbox-deploy. По команде пользователя вызывай deploy_oracle или deploy_github. Не выдумывай команды, используй только tools."
    while True:
        user_text = input("\nКоманда > ").strip()
        if user_text.lower() in ["exit", "quit", "выход"]:
            break
        if not user_text:
            continue
        try:
            resp = client.chat.completions.create(
                model="local-model",
                messages=[{"role": "system", "content": sys_prompt}, {"role": "user", "content": user_text}],
                tools=TOOLS,
                temperature=0.1
            )
            msg = resp.choices[0].message
            if msg.tool_calls:
                for tc in msg.tool_calls:
                    args = json.loads(tc.function.arguments or "{}")
                    if tc.function.name == "deploy_oracle":
                        print(run_oracle_deploy())
                    elif tc.function.name == "deploy_github":
                        print(run_github_deploy(**args))
            else:
                print(f"Qwen: {msg.content}")
        except Exception as e:
            print(f"Ошибка подключения к LM Studio (проверь, запущен ли Local Server на порту 1234): {e}")

if __name__ == "__main__":
    main()
