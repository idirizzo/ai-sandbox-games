#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""..."""
from __future__ import annotations

import html as _html
import json
import os
import re
import sys
import threading
import time
import webbrowser
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional, Tuple
from urllib.parse import parse_qs, quote, unquote, urlparse

# ---------- config ----------
BASE_DIR = Path(__file__).resolve().parent
DEFAULT_ROOTS = ("chat_logs", "code_logs")
LOG_SUFFIXES = {".log", ".jsonl", ".ndjson", ".txt"}
HOST = os.environ.get("LOGSTATS_HOST", "127.0.0.1")
PORT = int(os.environ.get("LOGSTATS_PORT", "8000"))
CACHE_TTL = float(os.environ.get("LOGSTATS_CACHE_TTL", "2.0"))
MAX_FILE_BYTES = 32 * 1024 * 1024
TAIL_BYTES = 4 * 1024 * 1024
MAX_DIALOG_MESSAGES = 2000
PREVIEW_LEN = 140
