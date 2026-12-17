from __future__ import annotations

import html
import json
import os
import re
import sys
import time
import traceback
from dataclasses import dataclass, field
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, quote, unquote, urlparse

APP_DIR = Path(__file__).resolve().parent
BASE_DIR = APP_DIR
DEFAULT_HOME = Path(r"D:\Projects\ai-sandbox")
ROOT_NAMES = ("chat_logs", "code_logs")
DEFAULT_SUFFIXES = (".log", ".jsonl", ".ndjson", ".txt")
SKIP_DIRS = {".git", ".venv", "__pycache__", "node_modules", ".idea", ".vscode"}
MAX_FILE_BYTES = 8 * 1024 * 1024
DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8765

ROLE_KEYS = ("role","from","author","sender","speaker","who","type")
TEXT_KEYS = ("text","content","message","msg","body","value","prompt","response")
TS_KEYS = ("ts","time","timestamp","date","datetime","created_at","created","when","day")
USER_TOKENS = {"user","human","me","you","client","tg","telegram","operator"}
BOT_TOKENS = {"assistant","bot","ai","gpt","model","server","agent","code_bot","system"}
