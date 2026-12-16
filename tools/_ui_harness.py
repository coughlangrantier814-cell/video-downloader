# -*- coding: utf-8 -*-
"""界面自检脚手架：用真实 App 类跑下载流程，便于截图验证。

用法：pythonw _ui_harness.py <url> [url...]
环境变量：
  VD_AUTOSTART   延迟毫秒后自动开始（默认 2500）
  VD_CANCEL_AT   延迟毫秒后自动取消（可选）
"""
import os
import sys
import tkinter as tk

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import app  # noqa: E402

urls = [value for value in sys.argv[1:] if value.strip()]
root = tk.Tk()
ui = app.App(root, initial_urls=urls)
start_delay = int(os.environ.get("VD_AUTOSTART", "2500"))
root.after(start_delay, ui.start)
cancel_at = os.environ.get("VD_CANCEL_AT")
if cancel_at:
    root.after(int(cancel_at), ui.cancel)
if os.environ.get("VD_OPEN_SETTINGS"):
    root.after(1200, ui.open_settings)
root.mainloop()
