# -*- coding: utf-8 -*-
"""视频下载器 —— 图形界面。"""

from __future__ import annotations

import ctypes
import os
import queue
import re
import sys
import threading
import traceback
import tkinter as tk
import tkinter.font as tkfont
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from urllib.parse import urlsplit

import browser_cookies
from core import (APP_NAME, BROWSERS, ENGINE_VERSION, QUALITY_OPTIONS, VERSION,
                  DownloadEngine, QueueLogger, cached_cookie_file,
                  cookie_cache_dir, find_ffmpeg, load_config, save_config)

BG = "#f2f4f7"
CARD = "#ffffff"
BORDER = "#e1e5eb"
TEXT = "#1b1f26"
MUTED = "#8b93a1"
ACCENT = "#2f6bff"
ACCENT_DARK = "#1f57e0"
OK = "#0b8a4b"
ERR = "#d93b30"
FONT_NAME = "Microsoft YaHei UI"

COOKIE_ERROR_RE = re.compile(
    r"(?i)(fresh cookies|cookies? (are )?needed|s_v_web_id|需要.*cookie)")


def is_cookie_error(message: str) -> bool:
    return bool(COOKIE_ERROR_RE.search(message or ""))


def human_size(num) -> str:
    try:
        value = float(num or 0)
    except (TypeError, ValueError):
        return ""
    if value < 1024:
        return f"{int(value)} B"
    for unit in ("KB", "MB", "GB", "TB"):
        value /= 1024.0
        if value < 1024 or unit == "TB":
            return f"{value:.1f} {unit}"
    return ""


class App:
    PLACEHOLDER = "在这里粘贴视频链接，一行一个，可批量下载（支持 1000+ 网站）"

    def __init__(self, root: tk.Tk, initial_urls=None):
        self.root = root
        self.cfg = load_config()
        self.ffmpeg = find_ffmpeg()
        self.events: "queue.Queue" = queue.Queue()
        self.cancel_event = threading.Event()
        self.running = False
        self.log_visible = False
        self.rows: dict = {}
        self._placeholder_on = True
        self._loading_urls = initial_urls or []
        self._cookie_prompted = False

        self._setup_style()
        self._build_menu()
        self._build_ui()
        self._apply_config()

        if self._loading_urls:
            self._insert_urls("\n".join(self._loading_urls))

        self.root.bind("<Control-Return>", lambda _e: self.start())
        self.root.bind("<Control-o>", lambda _e: self.choose_dir())
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        self.root.after(60, self._poll)

    # ------------------------------------------------------------------ 样式
    def _setup_style(self):
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        for name in ("TkDefaultFont", "TkTextFont", "TkMenuFont", "TkHeadingFont", "TkCaptionFont"):
            try:
                tkfont.nametofont(name).configure(family=FONT_NAME, size=10)
            except tk.TclError:
                pass

        style.configure(".", font=(FONT_NAME, 10), background=BG, foreground=TEXT)
        style.configure("TFrame", background=BG)
        style.configure("TLabel", background=BG, foreground=TEXT)
        style.configure("TButton", font=(FONT_NAME, 10), padding=(14, 7))

        style.configure("Primary.TButton", background=ACCENT, foreground="#ffffff",
                        borderwidth=0, focusthickness=0, padding=(26, 10),
                        font=(FONT_NAME, 10, "bold"))
        style.map("Primary.TButton",
                  background=[("disabled", "#b7cafc"), ("pressed", ACCENT_DARK), ("active", ACCENT_DARK)],
                  foreground=[("disabled", "#ffffff")])

        style.configure("Secondary.TButton", background="#ffffff", foreground="#364153",
                        bordercolor=BORDER, lightcolor=BORDER, darkcolor=BORDER,
                        relief="solid", borderwidth=1, padding=(14, 8))
        style.map("Secondary.TButton",
                  background=[("active", "#eef3ff"), ("pressed", "#e2ebff"), ("disabled", "#f5f6f8")],
                  foreground=[("disabled", "#a8afba")])

        style.configure("Ghost.TButton", background="#f2f4f7", foreground="#414b5a",
                        borderwidth=0, bumpwidth=0, padding=(12, 6), font=(FONT_NAME, 9))
        style.map("Ghost.TButton", background=[("active", "#e5eaf2"), ("pressed", "#dae1ec")])

        style.configure("Pick.TButton", background="#eaf1ff", foreground=ACCENT,
                        bordercolor="#c7d8ff", lightcolor="#c7d8ff", darkcolor="#c7d8ff",
                        relief="solid", borderwidth=1, padding=(12, 5),
                        font=(FONT_NAME, 9))
        style.map("Pick.TButton",
                  background=[("active", "#dce8ff"), ("pressed", "#cfe0ff")])

        style.configure("Card.TCheckbutton", background=CARD, foreground="#414b5a",
                        font=(FONT_NAME, 9))
        style.map("Card.TCheckbutton", background=[("active", CARD)],
                  indicatorcolor=[("selected", ACCENT), ("!selected", "#ffffff")])

        style.configure("TEntry", fieldbackground="#ffffff", bordercolor=BORDER,
                        lightcolor=BORDER, darkcolor=BORDER, padding=5)
        style.configure("TCombobox", fieldbackground="#ffffff", background="#ffffff",
                        bordercolor=BORDER, lightcolor=BORDER, darkcolor=BORDER,
                        arrowcolor="#5b6675", padding=4)
        style.map("TCombobox", fieldbackground=[("readonly", "#ffffff")],
                  selectbackground=[("readonly", "#ffffff")],
                  selectforeground=[("readonly", TEXT)])

        style.configure("Accent.Horizontal.TProgressbar", troughcolor="#ecf0f6",
                        background=ACCENT, bordercolor="#ecf0f6",
                        lightcolor=ACCENT, darkcolor=ACCENT, thickness=10)

        style.configure("Treeview", background=CARD, fieldbackground=CARD,
                        foreground=TEXT, rowheight=30, borderwidth=0, font=(FONT_NAME, 9))
        style.configure("Treeview.Heading", background="#f7f8fa", foreground="#5c6573",
                        relief="flat", font=(FONT_NAME, 9, "bold"), padding=(4, 6))
        style.map("Treeview.Heading", background=[("active", "#eef1f5")])
        style.map("Treeview", background=[("selected", "#e8efff")],
                  foreground=[("selected", TEXT)])

        self.root.option_add("*TCombobox*Listbox.font", (FONT_NAME, 10))
        self.root.option_add("*TCombobox*Listbox.selectBackground", ACCENT)
        self.root.option_add("*TCombobox*Listbox.selectForeground", "#ffffff")

    # ------------------------------------------------------------------ 菜单
    def _build_menu(self):
        menubar = tk.Menu(self.root, tearoff=0)
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="选择保存文件夹…", accelerator="Ctrl+O",
                              command=self.choose_dir)
        file_menu.add_command(label="打开下载文件夹", command=self.open_folder)
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self._on_close)
        menubar.add_cascade(label="文件", menu=file_menu)

        tools_menu = tk.Menu(menubar, tearoff=0)
        tools_menu.add_command(label="设置…", command=self.open_settings)
        self.show_log_var = tk.BooleanVar(value=False)
        tools_menu.add_checkbutton(label="显示日志", variable=self.show_log_var,
                                   command=self.toggle_log)
        tools_menu.add_separator()
        tools_menu.add_command(label="清除 Cookies 缓存", command=self.clear_cookies)
        menubar.add_cascade(label="工具", menu=tools_menu)

        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="使用说明", command=self.show_help)
        help_menu.add_command(label="关于", command=self.show_about)
        menubar.add_cascade(label="帮助", menu=help_menu)
        self.root.configure(menu=menubar)

    # ------------------------------------------------------------------ 界面
    def _card(self, parent):
        outer = tk.Frame(parent, bg=CARD, highlightbackground=BORDER,
                         highlightthickness=1, bd=0)
        inner = tk.Frame(outer, bg=CARD, padx=16, pady=14)
        inner.pack(fill="both", expand=True)
        return outer, inner

    def _build_ui(self):
        root = self.root
        root.title(f"{APP_NAME} v{VERSION}")
        root.configure(bg=BG)
        root.geometry(self.cfg.get("geometry") or "940x760")
        root.minsize(800, 580)

        try:
            icon = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent)) / "assets" / "app.ico"
            if icon.is_file():
                root.iconbitmap(default=str(icon))
        except tk.TclError:
            pass

        page = tk.Frame(root, bg=BG, padx=18, pady=14)
        page.pack(fill="both", expand=True)
        page.grid_columnconfigure(0, weight=1)
        page.grid_rowconfigure(4, weight=1)

        # 标题
        head = tk.Frame(page, bg=BG)
        head.grid(row=0, column=0, sticky="ew")
        tk.Label(head, text=APP_NAME, bg=BG, fg=TEXT,
                 font=(FONT_NAME, 17, "bold")).pack(side="left")
        tk.Label(head, text="粘贴链接 · 选择画质 · 一键下载", bg=BG, fg=MUTED,
                 font=(FONT_NAME, 9)).pack(side="left", padx=(12, 0), pady=(7, 0))
        tk.Label(head, text=f"v{VERSION}", bg=BG, fg="#b3bac5",
                 font=(FONT_NAME, 9)).pack(side="right", pady=(7, 0))

        # 链接输入
        card, body = self._card(page)
        card.grid(row=1, column=0, sticky="ew", pady=(12, 0))
        self.url_text = tk.Text(body, height=3, wrap="word", relief="flat",
                                bg="#fbfcfe", fg=TEXT, insertbackground=TEXT,
                                font=(FONT_NAME, 10), padx=10, pady=9, undo=True,
                                highlightthickness=1, highlightbackground="#dfe4ec",
                                highlightcolor=ACCENT)
        self.url_text.pack(fill="x")
        self._show_placeholder()
        self.url_text.bind("<FocusIn>", self._on_text_focus_in)
        self.url_text.bind("<FocusOut>", self._on_text_focus_out)
        self.url_text.bind("<Control-Return>", lambda _e: (self.start(), "break")[1])

        tools = tk.Frame(body, bg=CARD)
        tools.pack(fill="x", pady=(10, 0))
        ttk.Button(tools, text="粘贴", style="Ghost.TButton",
                   command=self.paste).pack(side="left")
        ttk.Button(tools, text="清空", style="Ghost.TButton",
                   command=self.clear_urls).pack(side="left", padx=(8, 0))
        tk.Label(tools, text="快捷键：Ctrl+Enter 开始下载", bg=CARD, fg="#a7aeb9",
                 font=(FONT_NAME, 9)).pack(side="right")

        # 选项
        card, body = self._card(page)
        card.grid(row=2, column=0, sticky="ew", pady=(10, 0))

        row1 = tk.Frame(body, bg=CARD)
        row1.pack(fill="x")
        tk.Label(row1, text="画质", bg=CARD, fg=MUTED,
                 font=(FONT_NAME, 9)).pack(side="left")
        self.quality_cb = ttk.Combobox(
            row1, state="readonly", width=19, font=(FONT_NAME, 10),
            values=[label for _key, label in QUALITY_OPTIONS])
        self.quality_cb.pack(side="left", padx=(8, 26))
        tk.Label(row1, text="保存到", bg=CARD, fg=MUTED,
                 font=(FONT_NAME, 9)).pack(side="left")
        self.dir_var = tk.StringVar()
        self.dir_entry = ttk.Entry(row1, textvariable=self.dir_var, font=(FONT_NAME, 9))
        self.dir_entry.pack(side="left", fill="x", expand=True, padx=(8, 8))
        self.dir_entry.bind("<Double-1>", lambda _e: self.choose_dir())
        ttk.Button(row1, text="选择文件夹", style="Pick.TButton",
                   command=self.choose_dir).pack(side="left")

        row2 = tk.Frame(body, bg=CARD)
        row2.pack(fill="x", pady=(12, 0))
        self.playlist_var = tk.BooleanVar(value=False)
        self.subs_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(row2, text="下载整个播放列表", variable=self.playlist_var,
                        style="Card.TCheckbutton").pack(side="left")
        ttk.Checkbutton(row2, text="下载字幕（如有）", variable=self.subs_var,
                        style="Card.TCheckbutton").pack(side="left", padx=(20, 0))

        ffmpeg_ok = bool(self.ffmpeg)
        engine_text = f"内核 yt-dlp {ENGINE_VERSION}　·　ffmpeg " + ("已就绪" if ffmpeg_ok else "缺失")
        self.engine_label = tk.Label(row2, text=engine_text, bg=CARD,
                                     fg=OK if ffmpeg_ok else ERR, font=(FONT_NAME, 9))
        self.engine_label.pack(side="right")

        # 操作栏
        bar = tk.Frame(page, bg=BG)
        bar.grid(row=3, column=0, sticky="ew", pady=(12, 0))
        self.start_btn = ttk.Button(bar, text="开始下载", style="Primary.TButton",
                                    command=self.start)
        self.start_btn.pack(side="left")
        self.cancel_btn = ttk.Button(bar, text="取消", style="Secondary.TButton",
                                     command=self.cancel, state="disabled")
        self.cancel_btn.pack(side="left", padx=(10, 0))
        ttk.Button(bar, text="打开文件夹", style="Secondary.TButton",
                   command=self.open_folder).pack(side="right")
        ttk.Button(bar, text="设置", style="Secondary.TButton",
                   command=self.open_settings).pack(side="right", padx=(0, 10))

        # 任务列表
        card, body = self._card(page)
        card.grid(row=4, column=0, sticky="nsew", pady=(12, 0))
        body.grid_rowconfigure(0, weight=1)
        body.grid_columnconfigure(0, weight=1)

        tree_wrap = tk.Frame(body, bg=CARD)
        tree_wrap.grid(row=0, column=0, sticky="nsew")
        cols = ("idx", "title", "status", "progress", "size", "speed")
        self.tree = ttk.Treeview(tree_wrap, columns=cols, show="headings",
                                 height=6, selectmode="browse")
        headings = {"idx": "#", "title": "标题", "status": "状态",
                    "progress": "进度", "size": "大小", "speed": "速度"}
        widths = {"idx": 42, "title": 430, "status": 130,
                  "progress": 68, "size": 96, "speed": 96}
        for col in cols:
            self.tree.heading(col, text=headings[col])
            self.tree.column(col, width=widths[col],
                             anchor="center" if col != "title" else "w",
                             stretch=(col == "title"))
        self.tree.tag_configure("wait", foreground=MUTED)
        self.tree.tag_configure("run", foreground=ACCENT)
        self.tree.tag_configure("ok", foreground=OK)
        self.tree.tag_configure("err", foreground=ERR)
        scroll = ttk.Scrollbar(tree_wrap, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        self.tree.bind("<Double-1>", self._open_row_file)

        self.empty_hint = tk.Label(tree_wrap, bg=CARD, fg="#b0b7c2", justify="center",
                                   font=(FONT_NAME, 10),
                                   text="还没有任务\n粘贴视频链接后点击「开始下载」")
        self.empty_hint.place(relx=0.5, rely=0.46, anchor="center")

        foot = tk.Frame(body, bg=CARD)
        foot.grid(row=1, column=0, sticky="ew", pady=(12, 0))
        foot.grid_columnconfigure(0, weight=1)
        self.overall = ttk.Progressbar(foot, maximum=100.0, value=0,
                                       style="Accent.Horizontal.TProgressbar")
        self.overall.grid(row=0, column=0, sticky="ew")
        self.pct_label = tk.Label(foot, text="0%", bg=CARD, fg=MUTED,
                                  font=(FONT_NAME, 9), width=5, anchor="e")
        self.pct_label.grid(row=0, column=1, padx=(10, 0))
        self.status_var = tk.StringVar(value="就绪")
        tk.Label(foot, textvariable=self.status_var, bg=CARD, fg="#5c6573",
                 font=(FONT_NAME, 9), anchor="w").grid(row=1, column=0, columnspan=2,
                                                       sticky="w", pady=(7, 0))

        # 日志
        self.log_wrap = tk.Frame(page, bg=BG)
        log_card, log_body = self._card(self.log_wrap)
        log_card.pack(fill="both", expand=True)
        log_body.pack_configure(padx=10, pady=10)
        self.log_text = tk.Text(log_body, height=6, wrap="word", relief="flat",
                                bg="#11161f", fg="#cfd8e6", insertbackground="#cfd8e6",
                                font=("Consolas", 9), padx=10, pady=8,
                                highlightthickness=0)
        log_scroll = ttk.Scrollbar(log_body, orient="vertical",
                                   command=self.log_text.yview)
        self.log_text.configure(yscrollcommand=log_scroll.set)
        self.log_text.pack(side="left", fill="both", expand=True)
        log_scroll.pack(side="right", fill="y")
        self.log_text.tag_configure("err", foreground="#ff8a80")
        self.log_text.tag_configure("warn", foreground="#ffd479")
        self.log_text.tag_configure("ok", foreground="#7ee2a8")
        self.log_text.tag_configure("cmd", foreground="#7fb1ff")
        self.log_text.configure(state="disabled")

    # ------------------------------------------------------------- 占位文字
    def _show_placeholder(self):
        self.url_text.delete("1.0", "end")
        self.url_text.insert("1.0", self.PLACEHOLDER)
        self.url_text.configure(fg="#a2aab6")
        self._placeholder_on = True

    def _clear_placeholder(self):
        if self._placeholder_on:
            self.url_text.delete("1.0", "end")
            self.url_text.configure(fg=TEXT)
            self._placeholder_on = False

    def _on_text_focus_in(self, _event=None):
        if self._placeholder_on:
            self._clear_placeholder()

    def _on_text_focus_out(self, _event=None):
        if not self.url_text.get("1.0", "end-1c").strip():
            self._show_placeholder()

    # ------------------------------------------------------------- 链接操作
    def _insert_urls(self, text):
        self._clear_placeholder()
        current = self.url_text.get("1.0", "end-1c").strip()
        if current:
            self.url_text.insert("end", "\n")
        self.url_text.insert("end", text.strip())
        self.url_text.see("end")
        self.url_text.focus_set()

    def paste(self):
        try:
            data = self.root.clipboard_get()
        except tk.TclError:
            return
        data = (data or "").strip()
        if not data:
            return
        self._insert_urls(data)

    def clear_urls(self):
        self.url_text.delete("1.0", "end")
        self._show_placeholder()
        self.status_var.set("就绪")

    @staticmethod
    def _normalize_url(text: str) -> str:
        text = text.strip().strip("，。；、,;")
        if not text:
            return ""
        if re.match(r"^[a-zA-Z][a-zA-Z0-9+.\-]*://", text):
            return text
        if re.match(r"^[\w.\-]+\.[a-zA-Z]{2,}(?:[/:?#]|$)", text):
            return "https://" + text
        return ""

    def collect_urls(self) -> list:
        if self._placeholder_on:
            return []
        raw = self.url_text.get("1.0", "end-1c")
        found = []
        for line in raw.splitlines():
            line = line.strip()
            if not line:
                continue
            matches = re.findall(r"https?://[^\s<>\"']+", line)
            if matches:
                found.extend(matches)
                continue
            for part in line.split():
                url = self._normalize_url(part)
                if url:
                    found.append(url)
        seen, urls = set(), []
        for url in found:
            url = url.rstrip("，。；、,;】）)")
            if url not in seen:
                seen.add(url)
                urls.append(url)
        return urls

    # ------------------------------------------------------------- 文件位置
    def choose_dir(self):
        path = filedialog.askdirectory(parent=self.root, title="选择保存位置",
                                       initialdir=self.dir_var.get() or os.path.expanduser("~"))
        if path:
            self.dir_var.set(str(Path(path)))

    def open_folder(self):
        folder = self.dir_var.get().strip()
        try:
            Path(folder).mkdir(parents=True, exist_ok=True)
            os.startfile(folder)  # noqa: S606 - Windows 资源管理器
        except OSError as exc:
            messagebox.showerror(APP_NAME, f"无法打开文件夹：\n{exc}", parent=self.root)

    def _open_row_file(self, _event=None):
        iid = self.tree.focus()
        row = self.rows.get(iid) or {}
        path = row.get("file") or ""
        if path and Path(path).is_file():
            try:
                os.startfile(path)  # noqa: S606
            except OSError:
                self.open_folder()
        elif row:
            self.open_folder()

    # ------------------------------------------------------------------ 日志
    def toggle_log(self):
        self.log_visible = not self.log_visible
        if hasattr(self, "show_log_var"):
            self.show_log_var.set(self.log_visible)
        if self.log_visible:
            self.log_wrap.grid(row=5, column=0, sticky="ew", pady=(10, 0))
        else:
            self.log_wrap.grid_remove()

    def _append_log(self, text, tag=""):
        text = str(text).rstrip()
        if not text:
            return
        self.log_text.configure(state="normal")
        self.log_text.insert("end", text + "\n", tag or ())
        lines = int(self.log_text.index("end-1c").split(".")[0])
        if lines > 600:
            self.log_text.delete("1.0", f"{lines - 400}.0")
        self.log_text.configure(state="disabled")
        self.log_text.see("end")

    # ------------------------------------------------------------------ 下载
    def start(self):
        if self.running:
            return
        urls = self.collect_urls()
        if not urls:
            messagebox.showwarning(APP_NAME, "请先粘贴至少一个视频链接。", parent=self.root)
            self.url_text.focus_set()
            return
        self._cookie_prompted = False
        self._begin_download(urls)

    def _begin_download(self, urls):
        if self.running:
            return
        save_dir = self.dir_var.get().strip()
        if not save_dir:
            messagebox.showwarning(APP_NAME, "请先选择保存位置。", parent=self.root)
            return
        try:
            Path(save_dir).mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            messagebox.showerror(APP_NAME, f"保存位置不可用：\n{exc}", parent=self.root)
            return

        if not self.ffmpeg:
            proceed = messagebox.askyesno(
                APP_NAME,
                "没有找到 ffmpeg.exe。\n\n高清视频的音视频合并、MP3 提取都将无法使用。\n仍要继续吗？",
                parent=self.root)
            if not proceed:
                return

        settings = self._settings()
        self.cancel_event.clear()
        self.running = True
        self.rows.clear()
        self.tree.delete(*self.tree.get_children())
        self.empty_hint.place_forget()
        self.overall.configure(value=0)
        self.pct_label.configure(text="0%")
        self.status_var.set(f"正在下载 {len(urls)} 个链接…")

        for index, url in enumerate(urls, 1):
            iid = f"t{index}"
            self.rows[iid] = {
                "idx": index, "url": url, "title": "", "status": "等待中",
                "state": "wait", "tag": "wait", "frac": None, "total": 0,
                "speed": None, "file": "",
            }
            self.tree.insert("", "end", iid=iid,
                             values=(index, url, "等待中", "—", "", ""),
                             tags=("wait",))

        self._set_busy(True)
        self._save_state(quiet=True)
        self._append_log(f"开始下载 {len(urls)} 个链接 → {save_dir}", "cmd")
        threading.Thread(target=self._worker, args=(urls, settings), daemon=True).start()

    def _settings(self) -> dict:
        idx = max(0, self.quality_cb.current())
        return {
            "save_dir": self.dir_var.get().strip(),
            "quality": QUALITY_OPTIONS[idx][0],
            "playlist": bool(self.playlist_var.get()),
            "subtitles": bool(self.subs_var.get()),
            "proxy": self.cfg.get("proxy", ""),
            "cookies_browser": self.cfg.get("cookies_browser", "不使用"),
            "fragments": int(self.cfg.get("fragments", 4) or 4),
        }

    def _set_busy(self, busy: bool):
        self.running = busy
        self.start_btn.configure(state="disabled" if busy else "normal")
        self.cancel_btn.configure(state="normal" if busy else "disabled")
        self.quality_cb.configure(state="disabled" if busy else "readonly")
        self.dir_entry.configure(state="disabled" if busy else "normal")

    def cancel(self):
        if not self.running:
            return
        self.cancel_event.set()
        self.status_var.set("正在取消…")
        self._append_log("已请求取消，等待当前任务停止…", "warn")
        for iid, row in self.rows.items():
            if row.get("state") == "run":
                row["status"] = "正在取消…"
                self._render_row(iid)

    # ------------------------------------------------------------ 后台线程
    def _emit(self, kind, **payload):
        self.events.put((kind, payload))

    def _row(self, iid, **changes):
        self._emit("row", iid=iid, changes=changes)

    def _worker(self, urls, settings):
        ok = fail = cancelled = 0
        cookie_failures = []
        try:
            for index, url in enumerate(urls, 1):
                iid = f"t{index}"
                if self.cancel_event.is_set():
                    self._row(iid, status="已取消", state="cancel", tag="wait")
                    cancelled += 1
                    continue

                self._row(iid, status="解析中…", state="run", tag="run")
                logger = QueueLogger(lambda message: self._emit("log", text=str(message)))

                task_settings = dict(settings)
                task_settings["cookiefile"] = cached_cookie_file(url)

                engine = DownloadEngine(
                    task_settings, self.ffmpeg, logger=logger,
                    cancel=self.cancel_event,
                    on_progress=lambda frac, speed, eta, total, title, iid=iid: self._row(
                        iid, frac=frac, speed=speed, total=total,
                        title=title or None, status="下载中…"),
                    on_phase=lambda text, title, iid=iid: self._row(
                        iid, status=text, title=title or None),
                )

                result = engine.download(url)
                if result.get("ok"):
                    ok += 1
                    file_path = result.get("file") or ""
                    size = 0
                    if file_path:
                        try:
                            size = Path(file_path).stat().st_size
                        except OSError:
                            size = 0
                    self._row(iid, status="完成", state="done", tag="ok", frac=1.0,
                              title=result.get("title") or None,
                              file=file_path, total=size or None)
                    self._emit("log", text=f"完成：{result.get('title') or url}", tag="ok")
                elif result.get("cancelled") or self.cancel_event.is_set():
                    cancelled += 1
                    self._row(iid, status="已取消", state="cancel", tag="wait")
                else:
                    fail += 1
                    self._row(iid, status="失败", state="fail", tag="err")
                    message = result.get("error", "")
                    self._emit("log", text=f"失败：{url}\n{message}", tag="err")
                    if is_cookie_error(message):
                        cookie_failures.append(url)
                    if result.get("hint"):
                        self._emit("log", text="提示：" + result["hint"], tag="warn")
        except Exception:  # noqa: BLE001 - 保住界面，把栈写进日志
            self._emit("log", text="内部错误：\n" + traceback.format_exc(), tag="err")
        finally:
            self._emit("finish", ok=ok, fail=fail, cancelled=cancelled,
                       cookie_failures=cookie_failures)

    # ------------------------------------------------------------ 事件循环
    def _poll(self):
        try:
            while True:
                kind, payload = self.events.get_nowait()
                try:
                    self._handle(kind, payload)
                except Exception:  # noqa: BLE001 - 单条事件出错不能拖垮界面
                    self._append_log("界面更新出错：\n" + traceback.format_exc(), "err")
        except queue.Empty:
            pass
        try:
            self.root.after(60, self._poll)
        except tk.TclError:
            return

    def _handle(self, kind, payload):
        if kind == "row":
            iid = payload["iid"]
            row = self.rows.get(iid)
            if row is None:
                return
            for key, value in payload["changes"].items():
                if value is not None:
                    row[key] = value
            self._render_row(iid)
            self._update_overall()
            if row.get("state") == "run" and row.get("status") == "下载中…" and row.get("title"):
                title = str(row["title"]).replace("\n", " ")
                if len(title) > 56:
                    title = title[:55] + "…"
                self.status_var.set(f"正在下载：{title}")
        elif kind == "log":
            tag = payload.get("tag", "")
            self._append_log(payload.get("text", ""), tag)
            if tag == "err" and not self.log_visible:
                self.toggle_log()
        elif kind == "finish":
            self._on_finish(payload)
        elif kind == "cookies_ready":
            self._append_log(f"已读取 {payload.get('count', 0)} 条 Cookies，开始重试…", "ok")
            self.status_var.set("Cookies 已就绪，正在重试…")
            self._begin_download(payload["urls"])
        elif kind == "cookie_error":
            self.status_var.set("读取 Cookies 失败")
            self._append_log("读取 Cookies 失败：" + payload.get("message", ""), "err")
            messagebox.showerror(APP_NAME, "读取 Cookies 失败：\n" + payload.get("message", ""),
                                 parent=self.root)

    def _render_row(self, iid):
        row = self.rows[iid]
        title = (row.get("title") or row.get("url") or "").replace("\n", " ")
        if len(title) > 74:
            title = title[:73] + "…"
        state = row.get("state")
        frac = row.get("frac")
        if state == "done":
            pct = "100%"
        elif frac is None:
            pct = "—"
        else:
            value = int(frac * 100)
            pct = f"{min(99, value) if state == 'run' else value}%"
        total = row.get("total") or 0
        size = human_size(total) if total else ""
        speed = f"{human_size(row.get('speed'))}/s" if row.get("speed") else ""
        try:
            self.tree.item(iid, values=(row.get("idx"), title, row.get("status"),
                                        pct, size, speed),
                           tags=(row.get("tag") or "wait",))
        except tk.TclError:
            pass

    def _update_overall(self):
        total = len(self.rows)
        if not total:
            self.overall.configure(value=0)
            self.pct_label.configure(text="0%")
            return
        finished = sum(1 for r in self.rows.values()
                       if r.get("state") in ("done", "fail", "cancel"))
        current = 0.0
        for row in self.rows.values():
            if row.get("state") == "run":
                current = row.get("frac") or 0.0
                break
        value = (finished + current) / total * 100 if self.running else finished / total * 100
        value = max(0.0, min(100.0, value))
        self.overall.configure(value=value)
        self.pct_label.configure(text=f"{int(round(value))}%")

    def _on_finish(self, payload):
        self.running = False
        self._set_busy(False)
        self._update_overall()
        ok = payload.get("ok", 0)
        fail = payload.get("fail", 0)
        cancelled = payload.get("cancelled", 0)
        parts = []
        if ok:
            parts.append(f"成功 {ok}")
        if fail:
            parts.append(f"失败 {fail}")
        if cancelled:
            parts.append(f"取消 {cancelled}")
        message = "下载结束：" + "，".join(parts) if parts else "下载结束"
        self.status_var.set(message)
        self._append_log("—— " + message + " ——", "ok" if not fail else "warn")
        if ok and not fail and not cancelled:
            try:
                self.root.bell()
            except tk.TclError:
                pass
        if ok and self.cfg.get("open_when_done"):
            try:
                os.startfile(self.dir_var.get())  # noqa: S606
            except OSError:
                pass
        cookie_urls = [url for url in (payload.get("cookie_failures") or [])
                       if "douyin.com" in url]
        if cookie_urls and not self._cookie_prompted:
            urls = list(cookie_urls)
            self.root.after(400, lambda: self._offer_cookie_help(urls))

    # -------------------------------------------------------- 浏览器 Cookies
    @staticmethod
    def _base_domain(host: str) -> str:
        parts = (host or "").lower().strip(".").split(".")
        return ".".join(parts[-2:]) if len(parts) >= 2 else (host or "")

    def _offer_cookie_help(self, urls):
        if self.running or not urls:
            return
        exe, _user_data, _profile = browser_cookies.browser_info("edge")
        if not exe:
            messagebox.showwarning(
                APP_NAME,
                "这个网站需要浏览器 Cookies，但本机没有找到 Edge。\n\n"
                "请安装 Edge，或在「设置」里配置代理后重试。",
                parent=self.root)
            return
        if browser_cookies.profile_locked("edge"):
            answer = messagebox.askyesno(
                APP_NAME,
                "这个网站需要浏览器 Cookies（访客身份即可，不用登录抖音）。\n\n"
                "Edge 正在运行时无法读取它的 Cookie 数据库。\n"
                "是否现在关闭 Edge 并自动读取 Cookies、继续下载？\n\n"
                "（重新打开 Edge 后，之前的标签页会恢复）",
                parent=self.root)
            if not answer:
                messagebox.showinfo(
                    APP_NAME,
                    "请手动退出 Edge 后，重新点击「开始下载」，程序会自动读取 Cookies。",
                    parent=self.root)
                return
            if not browser_cookies.close_browser("edge"):
                messagebox.showwarning(
                    APP_NAME,
                    "Edge 似乎仍在运行，无法读取 Cookie 数据库。\n\n"
                    "请完全退出 Edge（包括后台）后，再点一次「开始下载」。",
                    parent=self.root)
                return
        self._cookie_prompted = True
        self.status_var.set("正在读取 Edge Cookies…")
        self._append_log("正在从 Edge 读取 Cookies…", "cmd")
        hosts = []
        for url in urls:
            host = (urlsplit(url).hostname or "").lower()
            if host and host not in hosts:
                hosts.append(host)
        threading.Thread(target=self._cookie_worker, args=(urls, hosts),
                         daemon=True).start()

    def _cookie_worker(self, urls, hosts):
        try:
            bases = sorted({self._base_domain(host) for host in hosts if host})
            cookies = browser_cookies.extract_cookies(bases)
            if not cookies:
                raise RuntimeError(
                    "没有在 Edge 里找到相关网站的 Cookies。\n"
                    "请先在 Edge 中打开一次该网站（不用登录），再重试。")
            saved = 0
            for base in bases:
                subset = [c for c in cookies if browser_cookies._domain_match(
                    c.get("domain", ""), [base])]
                if subset:
                    browser_cookies.save_netscape(
                        subset, cookie_cache_dir() / f"{base}.txt")
                    saved += len(subset)
            self._emit("cookies_ready", urls=urls, count=saved)
        except Exception as exc:  # noqa: BLE001 - 把原因带回界面
            self._emit("cookie_error", message=str(exc))

    def clear_cookies(self):
        removed = 0
        folder = cookie_cache_dir()
        if folder.is_dir():
            for path in folder.glob("*.txt"):
                try:
                    path.unlink()
                    removed += 1
                except OSError:
                    pass
        messagebox.showinfo(APP_NAME, f"已清除 {removed} 个 Cookies 缓存文件。",
                            parent=self.root)

    # ------------------------------------------------------------------ 设置
    def open_settings(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("设置")
        dialog.configure(bg=BG)
        dialog.transient(self.root)
        dialog.resizable(False, False)
        dialog.grab_set()

        card, body = self._card(dialog)
        card.pack(fill="both", expand=True, padx=16, pady=16)
        body.grid_columnconfigure(1, weight=1)

        proxy_var = tk.StringVar(value=self.cfg.get("proxy", ""))
        cookie_var = tk.StringVar(value=self.cfg.get("cookies_browser", "不使用"))
        frag_var = tk.IntVar(value=int(self.cfg.get("fragments", 4) or 4))
        open_var = tk.BooleanVar(value=bool(self.cfg.get("open_when_done", False)))

        label_kw = {"bg": CARD, "fg": "#414b5a", "font": (FONT_NAME, 9), "anchor": "w"}

        tk.Label(body, text="网络代理", **label_kw).grid(row=0, column=0, sticky="w", pady=(0, 4))
        ttk.Entry(body, textvariable=proxy_var, font=(FONT_NAME, 9)).grid(
            row=0, column=1, sticky="ew", padx=(12, 0), pady=(0, 4))
        tk.Label(body, text="留空表示不使用。例：http://127.0.0.1:7890", bg=CARD,
                 fg="#a3abb7", font=(FONT_NAME, 8)).grid(row=1, column=1, sticky="w",
                                                         padx=(12, 0))

        tk.Label(body, text="浏览器 Cookies", **label_kw).grid(row=2, column=0,
                                                                sticky="w", pady=(14, 4))
        ttk.Combobox(body, textvariable=cookie_var, state="readonly",
                     values=BROWSERS, font=(FONT_NAME, 9)).grid(
            row=2, column=1, sticky="w", padx=(12, 0), pady=(14, 4))
        tk.Label(body, text="遇到“需要登录 / 人机验证”时，选择已登录该网站的浏览器。",
                 bg=CARD, fg="#a3abb7", font=(FONT_NAME, 8)).grid(
            row=3, column=1, sticky="w", padx=(12, 0))

        tk.Label(body, text="分片并发数", **label_kw).grid(row=4, column=0,
                                                             sticky="w", pady=(14, 4))
        ttk.Spinbox(body, from_=1, to=8, textvariable=frag_var, width=5,
                    font=(FONT_NAME, 9)).grid(row=4, column=1, sticky="w",
                                              padx=(12, 0), pady=(14, 4))
        tk.Label(body, text="网络较慢时调低可提高稳定性。", bg=CARD, fg="#a3abb7",
                 font=(FONT_NAME, 8)).grid(row=5, column=1, sticky="w", padx=(12, 0))

        ttk.Checkbutton(body, text="全部完成后自动打开下载文件夹", variable=open_var,
                        style="Card.TCheckbutton").grid(row=6, column=0, columnspan=2,
                                                        sticky="w", pady=(18, 0))

        buttons = tk.Frame(body, bg=CARD)
        buttons.grid(row=7, column=0, columnspan=2, sticky="e", pady=(20, 0))

        def apply_and_close():
            self.cfg["proxy"] = proxy_var.get().strip()
            self.cfg["cookies_browser"] = cookie_var.get()
            try:
                self.cfg["fragments"] = max(1, min(8, int(frag_var.get())))
            except (tk.TclError, ValueError):
                self.cfg["fragments"] = 4
            self.cfg["open_when_done"] = bool(open_var.get())
            save_config(self.cfg)
            dialog.destroy()

        ttk.Button(buttons, text="保存", style="Primary.TButton",
                   command=apply_and_close).pack(side="right")
        ttk.Button(buttons, text="取消", style="Secondary.TButton",
                   command=dialog.destroy).pack(side="right", padx=(0, 10))

        dialog.update_idletasks()
        x = self.root.winfo_rootx() + (self.root.winfo_width() - dialog.winfo_width()) // 2
        y = self.root.winfo_rooty() + (self.root.winfo_height() - dialog.winfo_height()) // 3
        dialog.geometry(f"+{max(0, x)}+{max(0, y)}")
        dialog.wait_window()

    # ------------------------------------------------------------------ 帮助
    def show_help(self):
        readme = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent)) / "使用说明.txt"
        if readme.is_file():
            try:
                os.startfile(str(readme))  # noqa: S606
                return
            except OSError:
                pass
        messagebox.showinfo(
            "使用说明",
            "1. 复制视频链接，粘贴到窗口里（一行一个）。\n"
            "2. 选择画质与保存位置。\n"
            "3. 点击“开始下载”，完成后双击列表中的任务可播放文件。\n\n"
            "小技巧：\n"
            "· B 站高清、YouTube 4K 会自动合并音视频。\n"
            "· 需要登录的视频，请在“设置”里选择浏览器 Cookies。\n"
            "· 网络不通时，在“设置”里填写代理。",
            parent=self.root)

    def show_about(self):
        messagebox.showinfo(
            f"关于 {APP_NAME}",
            f"{APP_NAME} v{VERSION}\n\n"
            f"下载内核：yt-dlp {ENGINE_VERSION}\n"
            f"ffmpeg：{self.ffmpeg or '未找到'}\n\n"
            "请遵守各网站服务条款与版权规定，仅下载你有权保存的内容。",
            parent=self.root)

    # ------------------------------------------------------------------ 状态
    def _apply_config(self):
        self.dir_var.set(self.cfg.get("save_dir") or "")
        keys = [key for key, _label in QUALITY_OPTIONS]
        try:
            index = keys.index(self.cfg.get("quality", "best"))
        except ValueError:
            index = 0
        self.quality_cb.current(index)
        self.playlist_var.set(bool(self.cfg.get("playlist")))
        self.subs_var.set(bool(self.cfg.get("subtitles")))
        if self.cfg.get("show_log"):
            self.toggle_log()

    def _save_state(self, quiet=False):
        keys = [key for key, _label in QUALITY_OPTIONS]
        index = max(0, self.quality_cb.current())
        self.cfg.update({
            "save_dir": self.dir_var.get().strip() or self.cfg.get("save_dir", ""),
            "quality": keys[index],
            "playlist": bool(self.playlist_var.get()),
            "subtitles": bool(self.subs_var.get()),
            "show_log": self.log_visible,
        })
        try:
            self.cfg["geometry"] = self.root.geometry()
        except tk.TclError:
            pass
        save_config(self.cfg)
        if not quiet:
            self.status_var.set("设置已保存")

    def _on_close(self):
        if self.running:
            if not messagebox.askyesno(APP_NAME, "正在下载，确定要退出吗？\n未完成的任务会中断。",
                                       parent=self.root):
                return
            self.cancel_event.set()
        self._save_state(quiet=True)
        try:
            self.root.destroy()
        except tk.TclError:
            pass


def enable_dpi_awareness():
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:  # noqa: BLE001
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:  # noqa: BLE001
            pass


def main():
    if sys.stdout is None:
        sys.stdout = open(os.devnull, "w", encoding="utf-8")
    if sys.stderr is None:
        sys.stderr = open(os.devnull, "w", encoding="utf-8")
    enable_dpi_awareness()
    root = tk.Tk()
    App(root, initial_urls=[arg for arg in sys.argv[1:] if arg.strip()])
    root.mainloop()


if __name__ == "__main__":
    main()
