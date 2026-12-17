#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
logstatsweb -- web-дашборд поверх локальных логов чата и кодового бота.

Запуск:      python app.py
Диагностика: python app.py --print-roots
Параметры:   --host, --port, --print-roots

Источники корневых папок (по приоритету):
  1. LOGSTATS_ROOTS   - список путей (разделители: ; , | или перевод строки)
  2. roots.txt        - рядом с app.py, построчно, комментарии через #
  3. LOGSTATS_HOME / DEFAULT_HOME -> <home>/chat_logs и <home>/code_logs
  4. fallback         - BASE_DIR (папка app.py) / chat_logs|code_logs

Переменные окружения:
  LOGSTATS_ROOTS, LOGSTATS_HOME, LOGSTATS_HOST, LOGSTATS_PORT, LOGSTATS_SUFFIXES
"""
