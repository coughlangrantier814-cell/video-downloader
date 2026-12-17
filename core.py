# -*- coding: utf-8 -*-
"""下载内核：封装 yt-dlp，供图形界面与命令行共用。"""

from __future__ import annotations

import json
import os
import re
import shutil
import sys
import threading
import time
from pathlib import Path
from urllib.parse import urlsplit

import yt_dlp
from yt_dlp.utils import DownloadCancelled

import yt_patches
from i18n import tr

yt_patches.apply()

APP_NAME = "视频下载器"
VERSION = "1.2.0"
ENGINE_VERSION = getattr(getattr(yt_dlp, "version", None), "__version__", "?")

THEME_IDS = ("light", "dark", "ocean", "forest", "sakura", "sunset", "custom")
DEFAULT_CUSTOM_COLORS = {
    "bg": "#f2f4f7",
    "card": "#ffffff",
    "text": "#1b1f26",
    "accent": "#2f6bff",
}
_HEX_COLOR_RE = re.compile(r"^#[0-9a-fA-F]{6}$")

# 画质选项：(配置值, 显示名)
QUALITY_OPTIONS = [
    ("best", "最高画质 · 自动合并"),
    ("2160", "2160p / 4K"),
    ("1080", "1080p"),
    ("720", "720p"),
    ("480", "480p"),
    ("mp3", "仅音频 · MP3"),
    ("m4a", "仅音频 · M4A"),
]

BROWSERS = ["不使用", "Edge", "Chrome", "Firefox", "Brave", "Opera", "Vivaldi"]

_BROWSER_KEYS = {
    "Edge": "edge",
    "Chrome": "chrome",
    "Firefox": "firefox",
    "Brave": "brave",
    "Opera": "opera",
    "Vivaldi": "vivaldi",
}

DEFAULT_CONFIG = {
    "save_dir": "",
    "quality": "best",
    "playlist": False,
    "subtitles": False,
    "proxy": "",
    "cookies_browser": "不使用",
    "fragments": 4,
    "open_when_done": False,
    "show_log": False,
    "geometry": "",
    "theme": "light",
    "custom_colors": dict(DEFAULT_CUSTOM_COLORS),
    "language": "zh",
}

_POST_PROCESSORS = {
    "Merger": "正在合并音视频…",
    "FFmpegExtractAudio": "正在提取音频…",
    "FFmpegMetadata": "正在写入元数据…",
    "MoveFiles": "正在整理文件…",
    "EmbedThumbnail": "正在嵌入封面…",
    "FFmpegVideoRemuxer": "正在转换封装…",
    "FFmpegVideoConvertor": "正在转码…",
    "SplitChapters": "正在切分章节…",
}

_HINTS = [
    (r"Sign in to confirm|not a bot|confirm you.?re not a bot",
     "该网站要求登录验证：请在「设置」中选择浏览器 Cookies，或配置代理后再试。"),
    (r"Private video|members-only|login required|需要登录|This video is private|premium",
     "视频需要登录或会员权限：在「设置」中启用浏览器 Cookies 后重试。"),
    (r"Unable to download webpage|Failed to resolve|getaddrinfo|timed out|Connection|ProxyError|SSL|handshake",
     "网络连接失败：请检查网络，或在「设置」中填写代理（例如 http://127.0.0.1:7890）。"),
    (r"Unsupported URL|No suitable|no video|Unable to extract",
     "这个链接不受支持，或页面里没有可下载的视频。"),
    (r"ffmpeg|ffprobe",
     "缺少 ffmpeg，无法合并音视频：请确认 ffmpeg.exe 与程序放在同一文件夹。"),
    (r"HTTP Error 403",
     "服务器拒绝了请求（403）：可能需要 Cookies 或代理。"),
    (r"HTTP Error 404",
     "链接无效或视频已被删除（404）。"),
    (r"HTTP Error 429|Too Many Requests",
     "请求过于频繁（429）：请稍后再试，或配置代理。"),
    (r"Fresh cookies|cookies? are needed|cookie.*needed|s_v_web_id",
     "该网站需要浏览器 Cookies（抖音常见）：程序会引导你关闭浏览器自动读取，读取后自动重试。"),
    (r"geo|not available in your country|地区",
     "该视频存在地区限制：请使用相应地区的代理。"),
]


def app_base_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def bundled_path(*parts) -> Path:
    root = Path(getattr(sys, "_MEIPASS", str(app_base_dir())))
    return root.joinpath(*parts)


def find_ffmpeg() -> str:
    """优先使用程序目录旁的 ffmpeg.exe，方便免安装分发。"""
    candidates = [
        app_base_dir() / "ffmpeg.exe",
        app_base_dir() / "bin" / "ffmpeg.exe",
        bundled_path("ffmpeg.exe"),
        bundled_path("assets", "ffmpeg.exe"),
    ]
    for path in candidates:
        if path.is_file():
            return str(path)
    on_path = shutil.which("ffmpeg")
    if on_path:
        return on_path
    try:  # 开发环境：pip 安装的 imageio-ffmpeg 自带二进制
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return ""


def default_download_dir() -> str:
    downloads = Path.home() / "Downloads"
    return str(downloads if downloads.is_dir() else Path.home())


def config_dir() -> Path:
    appdata = os.environ.get("APPDATA")
    base = Path(appdata) if appdata else Path.home() / ".config"
    return base / "VideoDownloader"


def cookie_cache_dir() -> Path:
    return config_dir() / "cookies"


def cached_cookie_file(url: str) -> str:
    """把链接匹配到已缓存的 cookies.txt（按域名后缀匹配）。"""
    try:
        host = (urlsplit(url).hostname or "").lower()
    except ValueError:
        return ""
    folder = cookie_cache_dir()
    if not host or not folder.is_dir():
        return ""
    matches = []
    for path in folder.glob("*.txt"):
        domain = path.stem.lower()
        if host == domain or host.endswith("." + domain):
            matches.append((len(domain), str(path)))
    return max(matches)[1] if matches else ""


def load_config() -> dict:
    cfg = {k: (dict(v) if isinstance(v, dict) else v) for k, v in DEFAULT_CONFIG.items()}
    path = config_dir() / "config.json"
    try:
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        if isinstance(data, dict):
            cfg.update({k: v for k, v in data.items() if k in DEFAULT_CONFIG})
    except (OSError, ValueError):
        pass
    if not isinstance(cfg.get("save_dir"), str) or not cfg["save_dir"].strip():
        cfg["save_dir"] = default_download_dir()
    if cfg.get("quality") not in {key for key, _ in QUALITY_OPTIONS}:
        cfg["quality"] = "best"
    if cfg.get("cookies_browser") not in BROWSERS:
        cfg["cookies_browser"] = "不使用"
    if not isinstance(cfg.get("proxy"), str):
        cfg["proxy"] = ""
    for key in ("playlist", "subtitles", "open_when_done", "show_log"):
        cfg[key] = bool(cfg.get(key))
    try:
        cfg["fragments"] = max(1, min(8, int(cfg.get("fragments", 4) or 4)))
    except (TypeError, ValueError):
        cfg["fragments"] = 4
    if not isinstance(cfg.get("geometry"), str) or len(cfg["geometry"]) > 40:
        cfg["geometry"] = ""
    if cfg.get("theme") not in THEME_IDS:
        cfg["theme"] = "light"
    custom = cfg.get("custom_colors")
    if not isinstance(custom, dict):
        custom = {}
    clean_custom = {}
    for key, default in DEFAULT_CUSTOM_COLORS.items():
        value = custom.get(key)
        clean_custom[key] = value if isinstance(value, str) and _HEX_COLOR_RE.match(value) else default
    cfg["custom_colors"] = clean_custom
    if cfg.get("language") not in ("zh", "en"):
        cfg["language"] = "zh"
    return cfg


def save_config(cfg: dict) -> None:
    try:
        directory = config_dir()
        directory.mkdir(parents=True, exist_ok=True)
        path = directory / "config.json"
        tmp = path.with_suffix(".tmp")
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(cfg, fh, ensure_ascii=False, indent=2)
        os.replace(tmp, path)
    except OSError:
        pass


def format_selector(quality: str) -> str:
    """把界面上的画质选项翻译成 yt-dlp 的 format 表达式。"""
    if quality in ("mp3", "m4a"):
        return "bestaudio/best"
    if quality == "best":
        return "bestvideo*[ext=mp4]+bestaudio[ext=m4a]/bestvideo*+bestaudio/best"
    try:
        height = int(quality)
    except (TypeError, ValueError):
        return "bestvideo*+bestaudio/best"
    return (
        f"bestvideo*[height<={height}][ext=mp4]+bestaudio[ext=m4a]/"
        f"bestvideo*[height<={height}]+bestaudio/best[height<={height}]/best"
    )


def hint_for(message: str) -> str:
    text = message or ""
    for pattern, hint in _HINTS:
        if re.search(pattern, text, re.IGNORECASE):
            return tr(hint)
    return ""


class QueueLogger:
    """把 yt-dlp 的日志转交给界面线程。"""

    def __init__(self, put):
        self._put = put

    def debug(self, msg):
        if isinstance(msg, str) and msg.startswith("[debug]"):
            return
        self._put(str(msg))

    def info(self, msg):
        self._put(str(msg))

    def warning(self, msg):
        self._put(tr("注意：") + str(msg))

    def error(self, msg):
        self._put(tr("错误：") + str(msg))


class DownloadEngine:
    """一次下载任务的封装；线程安全，可被取消。"""

    def __init__(self, settings, ffmpeg="", on_progress=None, on_phase=None,
                 on_file=None, logger=None, cancel=None):
        self.settings = settings
        self.ffmpeg = ffmpeg
        self.on_progress = on_progress
        self.on_phase = on_phase
        self.on_file = on_file
        self.logger = logger
        self.cancel = cancel or threading.Event()
        self._last_emit = 0.0
        self._file = ""

    # ---------- yt-dlp 回调 ----------
    def _progress(self, data):
        if self.cancel.is_set():
            raise DownloadCancelled(tr("已取消"))
        status = data.get("status")
        info = data.get("info_dict") or {}
        title = info.get("title") or ""
        if status == "downloading":
            now = time.monotonic()
            if now - self._last_emit < 0.07:
                return
            self._last_emit = now
            total = data.get("total_bytes") or data.get("total_bytes_estimate") or 0
            done = data.get("downloaded_bytes") or 0
            fraction = (done / total) if total else None
            if self.on_progress:
                self.on_progress(fraction, data.get("speed"), data.get("eta"), total, title)
        elif status == "finished":
            if self.on_progress:
                self.on_progress(1.0, 0, 0, 0, title)
            if self.on_phase:
                self.on_phase(tr("下载完成，正在处理…"), title)
        elif status == "error":
            if self.on_phase:
                self.on_phase(tr("下载出错"), title)

    def _postprocessor(self, data):
        info = data.get("info_dict") or {}
        title = info.get("title") or ""
        if data.get("status") != "finished":
            name = data.get("postprocessor") or ""
            if self.on_phase and name in _POST_PROCESSORS:
                self.on_phase(tr(_POST_PROCESSORS[name]), title)
            return
        path = info.get("filepath")
        if path:
            self._file = str(path)
            if self.on_file:
                self.on_file(self._file)

    # ---------- 选项 ----------
    def build_opts(self) -> dict:
        s = self.settings
        opts = {
            "paths": {"home": s["save_dir"]},
            "outtmpl": {"default": "%(title).150B [%(id)s].%(ext)s"},
            "format": format_selector(s.get("quality", "best")),
            "windowsfilenames": True,
            "noplaylist": not s.get("playlist", False),
            "quiet": True,
            "no_warnings": False,
            "noprogress": True,
            "logger": self.logger,
            "progress_hooks": [self._progress],
            "postprocessor_hooks": [self._postprocessor],
            "retries": 10,
            "fragment_retries": 10,
            "socket_timeout": 30,
            "concurrent_fragment_downloads": int(s.get("fragments") or 4),
            "continuedl": True,
            "overwrites": False,
            "postprocessors": [{"key": "FFmpegMetadata", "add_metadata": True}],
        }
        if self.ffmpeg:
            opts["ffmpeg_location"] = self.ffmpeg
        if s.get("proxy"):
            opts["proxy"] = s["proxy"]
        cookie_file = s.get("cookiefile") or ""
        browser = s.get("cookies_browser") or "不使用"
        if cookie_file and Path(cookie_file).is_file():
            opts["cookiefile"] = cookie_file
        elif browser in _BROWSER_KEYS:
            opts["cookiesfrombrowser"] = (_BROWSER_KEYS[browser],)
        if s.get("subtitles"):
            opts.update({
                "writesubtitles": True,
                "writeautomaticsub": False,
                "subtitleslangs": ["zh-Hans", "zh-CN", "zh-TW", "zh", "en"],
                "subtitlesformat": "srt/best",
            })
        quality = s.get("quality", "best")
        if quality in ("mp3", "m4a"):
            opts["postprocessors"] = [
                {"key": "FFmpegExtractAudio", "preferredcodec": quality,
                 "preferredquality": "192"},
                {"key": "FFmpegMetadata", "add_metadata": True},
            ]
        return opts

    # ---------- 执行 ----------
    def download(self, url: str) -> dict:
        opts = self.build_opts()
        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=True)
        except Exception as exc:  # noqa: BLE001 - 需要把错误原样带回界面
            if self.cancel.is_set():
                return {"ok": False, "cancelled": True, "error": tr("已取消"), "title": ""}
            message = str(exc).strip() or exc.__class__.__name__
            return {"ok": False, "cancelled": False, "error": message,
                    "hint": hint_for(message), "title": ""}
        if info is None:
            return {"ok": False, "cancelled": False, "error": tr("未能获取视频信息"), "title": ""}
        title = info.get("title") or info.get("id") or ""
        file = self._file or self._guess_file(info)
        return {"ok": True, "cancelled": False, "error": "", "title": title, "file": file}

    @staticmethod
    def _guess_file(info: dict) -> str:
        for item in info.get("requested_downloads") or []:
            path = item.get("filepath")
            if path and Path(path).is_file():
                return str(path)
        path = info.get("filepath") or ""
        if path and Path(path).is_file():
            return str(path)
        return ""
