# -*- coding: utf-8 -*-
"""Lightweight i18n for the app (Chinese source strings -> English)."""

from __future__ import annotations

import threading

_LANG = "zh"
_LOCK = threading.Lock()

_LANGS = ("zh", "en")

EN = {
    # ---- app ----
    "视频下载器": "Video Downloader",
    "粘贴链接 · 选择画质 · 一键下载": "Paste link · Pick quality · One-click download",
    "在这里粘贴视频链接，一行一个，可批量下载（支持 1000+ 网站）":
        "Paste video links here, one per line (1000+ sites supported)",
    "经典浅色": "Classic Light",
    "暗夜黑": "Midnight Dark",
    "海洋蓝": "Ocean Blue",
    "森林绿": "Forest Green",
    "樱花粉": "Sakura Pink",
    "暖阳橙": "Sunset Orange",
    "自定义": "Custom",
    "选择保存文件夹…": "Choose output folder…",
    "打开下载文件夹": "Open download folder",
    "退出": "Exit",
    "文件": "File",
    "设置…": "Settings…",
    "显示日志": "Show log",
    "清除 Cookies 缓存": "Clear cookie cache",
    "工具": "Tools",
    "使用说明": "User guide",
    "关于": "About",
    "帮助": "Help",
    "选择文件夹": "Choose folder",
    "内核 yt-dlp ": "Engine: yt-dlp ",
    "已就绪": "Ready",
    "缺失": "Missing",
    "开始下载": "Start download",
    "取消": "Cancel",
    "打开文件夹": "Open folder",
    "设置": "Settings",
    "标题": "Title",
    "状态": "Status",
    "进度": "Progress",
    "大小": "Size",
    "速度": "Speed",
    "还没有任务\n粘贴视频链接后点击「开始下载」":
        'No tasks yet\nPaste video links and click "Start download"',
    "就绪": "Ready",
    "粘贴": "Paste",
    "清空": "Clear",
    "快捷键：Ctrl+Enter 开始下载": "Shortcut: Ctrl+Enter to start",
    "画质": "Quality",
    "保存到": "Save to",
    "下载整个播放列表": "Download whole playlist",
    "下载字幕（如有）": "Download subtitles (if any)",
    "选择保存位置": "Choose output folder",
    "无法打开文件夹：\n": "Cannot open folder:\n",
    "请先粘贴至少一个视频链接。": "Please paste at least one video link first.",
    "请先选择保存位置。": "Please choose an output folder first.",
    "保存位置不可用：\n": "Output folder unavailable:\n",
    "没有找到 ffmpeg.exe。\n\n高清视频的音视频合并、MP3 提取都将无法使用。\n仍要继续吗？":
        "ffmpeg.exe was not found.\n\nMerging video/audio and MP3 extraction will not work.\nContinue anyway?",
    "正在下载 {n} 个链接…": "Downloading {n} link(s)…",
    "等待中": "Waiting",
    "开始下载 {n} 个链接 → {dir}": "Starting {n} link(s) → {dir}",
    "正在取消…": "Cancelling…",
    "已请求取消，等待当前任务停止…": "Cancellation requested, waiting for the current task to stop…",
    "解析中…": "Resolving…",
    "下载中…": "Downloading…",
    "完成": "Done",
    "已取消": "Cancelled",
    "失败": "Failed",
    "完成：{title}": "Done: {title}",
    "失败：{url}\n{message}": "Failed: {url}\n{message}",
    "提示：": "Hint: ",
    "内部错误：\n": "Internal error:\n",
    "界面更新出错：\n": "UI update error:\n",
    "正在下载：{title}": "Downloading: {title}",
    "已读取 {n} 条 Cookies，开始重试…": "Loaded {n} cookie(s), retrying…",
    "Cookies 已就绪，正在重试…": "Cookies ready, retrying…",
    "读取 Cookies 失败": "Failed to read cookies",
    "读取 Cookies 失败：": "Failed to read cookies: ",
    "读取 Cookies 失败：\n": "Failed to read cookies:\n",
    "下载结束：{parts}": "Finished: {parts}",
    "成功 {n}": "Succeeded {n}",
    "失败 {n}": "Failed {n}",
    "取消 {n}": "Cancelled {n}",
    "下载结束": "Finished",
    "已清除 {n} 个 Cookies 缓存文件。": "Cleared {n} cookie cache file(s).",
    "正在读取 Edge Cookies…": "Reading Edge cookies…",
    "正在从 Edge 读取 Cookies…": "Reading cookies from Edge…",
    "这个网站需要浏览器 Cookies，但本机没有找到 Edge。\n\n请安装 Edge，或在「设置」里配置代理后重试。":
        "This site requires browser cookies, but Edge was not found.\n\nInstall Edge, or configure a proxy in Settings and retry.",
    "这个网站需要浏览器 Cookies（访客身份即可，不用登录抖音）。\n\nEdge 正在运行时无法读取它的 Cookie 数据库。\n是否现在关闭 Edge 并自动读取 Cookies、继续下载？\n\n（重新打开 Edge 后，之前的标签页会恢复）":
        "This site requires browser cookies (a guest identity is enough; no Douyin login needed).\n\nEdge is running, so its cookie database cannot be read.\nClose Edge now, read the cookies automatically, and continue?\n\n(Tabs will be restored when you reopen Edge.)",
    "请手动退出 Edge 后，重新点击「开始下载」，程序会自动读取 Cookies。":
        'Quit Edge manually, then click "Start download" again; cookies will be read automatically.',
    "Edge 似乎仍在运行，无法读取 Cookie 数据库。\n\n请完全退出 Edge（包括后台）后，再点一次「开始下载」。":
        'Edge still seems to be running; its cookie database cannot be read.\n\nFully quit Edge (including background processes), then click "Start download" again.',
    "没有在 Edge 里找到相关网站的 Cookies。\n请先在 Edge 中打开一次该网站（不用登录），再重试。":
        "No cookies for this site were found in Edge.\nOpen the site once in Edge (no login required), then retry.",
    "网络代理": "Network proxy",
    "留空表示不使用。例：http://127.0.0.1:7890": "Leave empty to disable. e.g. http://127.0.0.1:7890",
    "浏览器 Cookies": "Browser cookies",
    "遇到“需要登录 / 人机验证”时，选择已登录该网站的浏览器。":
        "For login / CAPTCHA-protected sites, choose a browser where you are logged in.",
    "分片并发数": "Fragment concurrency",
    "网络较慢时调低可提高稳定性。": "Lower this on slow networks for better stability.",
    "网络较慢时调低可提高稳定性；直链文件也会按此并发分段下载。":
        "Lower this on slow networks for better stability. Direct media URLs are also split across this many connections.",
    "全部完成后自动打开下载文件夹": "Open download folder when all tasks finish",
    "界面主题": "Theme",
    "界面语言": "Language",
    "自定义配色": "Custom colors",
    "点击色块可自定义颜色": "Click a swatch to customize its color",
    "外观已保存，当前有任务在运行，下次启动生效。":
        "Settings saved. They will take effect on the next launch while tasks are running.",
    "保存": "Save",
    "选择{label}颜色": "Choose {label} color",
    "背景": "Background",
    "卡片": "Card",
    "文字": "Text",
    "强调": "Accent",
    "使用说明.txt": "使用说明.txt",
    "1. 复制视频链接，粘贴到窗口里（一行一个）。\n2. 选择画质与保存位置。\n3. 点击“开始下载”，完成后双击列表中的任务可播放文件。\n\n小技巧：\n· B 站高清、YouTube 4K 会自动合并音视频。\n· 需要登录的视频，请在“设置”里选择浏览器 Cookies。\n· 网络不通时，在“设置”里填写代理。":
        '1. Copy a video link and paste it into the window (one per line).\n2. Choose quality and output folder.\n3. Click "Start download"; double-click a finished task to play the file.\n\nTips:\n· Bilibili HD and YouTube 4K merge video/audio automatically.\n· For login-protected videos, choose browser cookies in Settings.\n· For network issues, set a proxy in Settings.',
    "关于 {name}": "About {name}",
    "下载内核：yt-dlp ": "Engine: yt-dlp ",
    "ffmpeg：": "ffmpeg: ",
    "未找到": "Not found",
    "本工具仅用于下载你有权保存的内容，不处理 DRM、不绕过付费墙。\n完整免责声明、合规说明与第三方许可见程序目录中的\nDISCLAIMER.md / COMPLIANCE.md / THIRD_PARTY_NOTICES.md / licenses/。":
        "This tool is only for downloading content you have the right to save; it does not bypass DRM or paywalls.\nFull disclaimer, compliance statement, and third-party notices are in the program folder:\nDISCLAIMER.md / COMPLIANCE.md / THIRD_PARTY_NOTICES.md / licenses/.",
    "设置已保存": "Settings saved",
    "正在读取浏览器 Cookies，请稍候再退出。": "Reading browser cookies; please wait before exiting.",
    "正在下载，确定要退出吗？\n未完成的任务会中断。":
        "Downloading in progress. Exit anyway?\nUnfinished tasks will be interrupted.",
    "不使用": "None",
    # ---- core ----
    "最高画质 · 自动合并": "Best quality · Auto merge",
    "仅音频 · MP3": "Audio only · MP3",
    "仅音频 · M4A": "Audio only · M4A",
    "正在合并音视频…": "Merging audio and video…",
    "正在提取音频…": "Extracting audio…",
    "正在写入元数据…": "Writing metadata…",
    "正在整理文件…": "Organizing files…",
    "正在嵌入封面…": "Embedding thumbnail…",
    "正在转换封装…": "Remuxing…",
    "正在转码…": "Transcoding…",
    "正在切分章节…": "Splitting chapters…",
    "使用多线程直链下载（{n} 个连接）": "Using multi-connection direct download ({n} connections)",
    "该网站要求登录验证：请在「设置」中选择浏览器 Cookies，或配置代理后再试。":
        "This site requires login verification: choose browser cookies in Settings, or configure a proxy, then retry.",
    "视频需要登录或会员权限：在「设置」中启用浏览器 Cookies 后重试。":
        "This video requires login or membership: enable browser cookies in Settings and retry.",
    "网络连接失败：请检查网络，或在「设置」中填写代理（例如 http://127.0.0.1:7890）。":
        "Network connection failed: check your network, or set a proxy in Settings (e.g. http://127.0.0.1:7890).",
    "这个链接不受支持，或页面里没有可下载的视频。":
        "This link is not supported, or the page has no downloadable video.",
    "缺少 ffmpeg，无法合并音视频：请确认 ffmpeg.exe 与程序放在同一文件夹。":
        "ffmpeg is missing; cannot merge audio/video. Make sure ffmpeg.exe is in the same folder as the app.",
    "服务器拒绝了请求（403）：可能需要 Cookies 或代理。":
        "The server rejected the request (403): cookies or a proxy may be needed.",
    "链接无效或视频已被删除（404）。": "Invalid link or the video has been deleted (404).",
    "请求过于频繁（429）：请稍后再试，或配置代理。":
        "Too many requests (429): try again later or configure a proxy.",
    "该网站需要浏览器 Cookies（抖音常见）：程序会引导你关闭浏览器自动读取，读取后自动重试。":
        "This site requires browser cookies (common on Douyin): the app will guide you to close the browser and read them automatically, then retry.",
    "该视频存在地区限制：请使用相应地区的代理。":
        "This video is region-restricted: use a proxy in the appropriate region.",
    "注意：": "Note: ",
    "错误：": "Error: ",
    "未能获取视频信息": "Could not retrieve video information",
    "下载完成，正在处理…": "Download complete, processing…",
    "下载出错": "Download error",
    # ---- browser_cookies ----
    "没有找到 Edge/Chrome": "Edge/Chrome not found",
    "浏览器启动超时（Edge 可能仍在后台运行）":
        "Browser startup timed out (Edge may still be running in the background)",
    "DevTools 端口文件格式异常": "Invalid DevTools port file",
}


def set_language(lang: str) -> None:
    global _LANG
    with _LOCK:
        _LANG = lang if lang in _LANGS else "zh"


def get_language() -> str:
    with _LOCK:
        return _LANG


def tr(text: str, **kwargs) -> str:
    """Translate a Chinese source string to the current language."""
    value = str(text)
    if get_language() == "en":
        value = EN.get(value, value)
    if kwargs:
        try:
            return value.format(**kwargs)
        except (KeyError, IndexError, ValueError):
            return value
    return value
