# -*- coding: utf-8 -*-
"""Chess 8x8 — сервер + клиент в одном файле, порт 8081."""
import json, threading, webbrowser, http.server

PORT = 8081
START = ("RNBQKBNR","PPPPPPPP","","","","","","","pppppppp","rnbqkbnr") -> flatten
