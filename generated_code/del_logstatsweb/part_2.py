#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""logstatsweb ..."""
from __future__ import annotations
import os, re, json, html, sys, time
from datetime import datetime
from pathlib import Path
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs, quote

APP_DIR = Path(__file__).resolve().parent
BASE_DIR = APP_DIR  # keep name for compat? Actually BASE_DIR should be project dir.
