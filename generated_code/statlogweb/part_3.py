DEFAULT_ROOT_NAMES = ("chat_logs", "code_logs")

def _split_env(value):
    parts = [p.strip() for p in re.split(r"[;:]|\|", value) if p.strip()]  # careful with Windows paths D:\... containing ':'
