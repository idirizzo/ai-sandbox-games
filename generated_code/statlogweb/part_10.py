#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
logstatsweb - web dashboard over local chat/code logs.
...
"""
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

# ---------------------------------------------------------------- constants
APP_DIR = Path(__file__).resolve().parent
BASE_DIR = APP_DIR                      # legacy: folder of app.py
DEFAULT_HOME = Path(r"D:\Projects\ai-sandbox")
ROOT_NAMES = ("chat_logs", "code_logs")
DEFAULT_SUFFIXES = (".log", ".jsonl", ".ndjson", ".txt")
MAX_FILE_BYTES = 8 * 1024 * 1024
HOST, PORT from env LOGSTATS_HOST/LOGSTATS_PORT default 127.0.0.1:8765
