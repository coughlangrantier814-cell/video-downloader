# -*- coding: utf-8 -*-
"""从本机浏览器读取 Cookies（通过 DevTools 协议，绕开加密数据库）。

抖音等站点要求“新鲜 Cookies”，但 Chromium 127+ 的 Cookie 用 App-Bound 加密，
yt-dlp 自带的 --cookies-from-browser 在 Edge 158 上读不出来。
这里的做法：让 Edge 自己解密——用无头模式启动（读取本地 profile），
通过 CDP 的 Storage.getCookies 拿到明文 Cookie。
"""

from __future__ import annotations

import json
import os
import subprocess
import time
import urllib.request
from pathlib import Path

from i18n import tr

EDGE_CANDIDATES = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]
CHROME_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
]

NO_WINDOW = 0x08000000  # CREATE_NO_WINDOW


def _first_file(paths) -> str:
    for path in paths:
        if os.path.isfile(path):
            return path
    return ""


def browser_info(browser: str = "edge"):
    """返回 (exe, user_data_dir, profile) 或 ("", None, "")。"""
    local = os.environ.get("LOCALAPPDATA", "")
    if browser == "edge":
        exe = _first_file(EDGE_CANDIDATES)
        user_data = Path(local) / "Microsoft" / "Edge" / "User Data"
    else:
        exe = _first_file(CHROME_CANDIDATES)
        user_data = Path(local) / "Google" / "Chrome" / "User Data"
    if not exe or not user_data.is_dir():
        return "", None, ""
    profile = "Default"
    try:
        state = json.loads((user_data / "Local State").read_text(encoding="utf-8"))
        profile = (state.get("profile") or {}).get("last_used") or "Default"
    except (OSError, ValueError):
        pass
    return exe, user_data, profile


def is_running(browser: str = "edge") -> bool:
    image = "msedge.exe" if browser == "edge" else "chrome.exe"
    try:
        out = subprocess.run(
            ["tasklist", "/FI", f"IMAGENAME eq {image}", "/NH"],
            capture_output=True, timeout=10, creationflags=NO_WINDOW)
        return image.encode() in out.stdout.lower()
    except (OSError, subprocess.SubprocessError):
        return False


def profile_locked(browser: str = "edge") -> bool:
    """浏览器是否正占用 Cookie 数据库（有浏览器进程在跑）。"""
    _exe, user_data, profile = browser_info(browser)
    if not user_data:
        return False
    db = Path(user_data) / profile / "Network" / "Cookies"
    if not db.is_file():
        return False
    try:
        with open(db, "rb"):
            return False
    except OSError:
        return True


def close_browser(browser: str = "edge", wait: float = 15.0) -> bool:
    """关闭浏览器（先礼后兵），成功返回 True。"""
    image = "msedge.exe" if browser == "edge" else "chrome.exe"
    subprocess.run(["taskkill", "/IM", image], capture_output=True, timeout=15,
                   creationflags=NO_WINDOW)
    deadline = time.time() + 5
    while time.time() < deadline and profile_locked(browser):
        time.sleep(0.3)
    if profile_locked(browser):
        subprocess.run(["taskkill", "/F", "/IM", image], capture_output=True,
                       timeout=15, creationflags=NO_WINDOW)
        deadline = time.time() + wait
        while time.time() < deadline and profile_locked(browser):
            time.sleep(0.3)
    return not profile_locked(browser)


def _read_devtools_port(path: Path, timeout: float) -> tuple:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
            if len(lines) >= 2 and lines[0].strip().isdigit():
                return int(lines[0].strip()), lines[1].strip()
        except OSError:
            pass
        time.sleep(0.2)
    return 0, ""


def _cdp_call(ws, mid, method, params=None):
    ws.send(json.dumps({"id": mid, "method": method, "params": params or {}}))
    while True:
        message = json.loads(ws.recv())
        if message.get("id") == mid:
            return message


def extract_cookies(domains, exe="", user_data=None, profile="Default",
                    timeout=25.0) -> list:
    """启动无头浏览器读取本地 profile 的 Cookies，按域名过滤。"""
    import websocket  # 延迟导入，避免启动期依赖

    if not exe:
        exe, user_data, profile = browser_info("edge")
    if not exe or not user_data:
        raise RuntimeError(tr("没有找到 Edge/Chrome"))

    user_data = Path(user_data)
    port_file = user_data / "DevToolsActivePort"
    try:
        port_file.unlink()
    except OSError:
        pass

    args = [
        exe,
        "--headless=new",
        "--remote-debugging-port=0",
        "--remote-debugging-address=127.0.0.1",
        f"--user-data-dir={user_data}",
        "--profile-directory=" + profile,
        "--no-first-run",
        "--no-default-browser-check",
        "--remote-allow-origins=*",
        "--disable-gpu",
        "--disable-extensions",
        "about:blank",
    ]
    proc = subprocess.Popen(args, stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL, creationflags=NO_WINDOW)
    ws = None
    try:
        port, ws_path = _read_devtools_port(port_file, timeout)
        if not port:
            raise RuntimeError(tr("浏览器启动超时（Edge 可能仍在后台运行）"))
        if not ws_path.startswith("/devtools/browser/"):
            raise RuntimeError(tr("DevTools 端口文件格式异常"))
        ws = websocket.create_connection(
            f"ws://127.0.0.1:{port}{ws_path}", timeout=15, suppress_origin=True)
        result = _cdp_call(ws, 1, "Storage.getCookies")["result"]["cookies"]
        try:
            _cdp_call(ws, 2, "Browser.close")
        except Exception:  # noqa: BLE001 - 关闭失败不影响结果
            pass
        return [c for c in result if _domain_match(c.get("domain", ""), domains)]
    finally:
        try:
            if ws:
                ws.close()
        except Exception:  # noqa: BLE001
            pass
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                           capture_output=True, creationflags=NO_WINDOW)
        try:
            port_file.unlink()
        except OSError:
            pass


def _domain_match(cookie_domain: str, domains) -> bool:
    host = cookie_domain.lstrip(".").lower()
    for domain in domains:
        domain = domain.lower().lstrip(".")
        if host == domain or host.endswith("." + domain):
            return True
    return False


def to_netscape(cookies) -> str:
    lines = ["# Netscape HTTP Cookie File", ""]
    for cookie in cookies:
        domain = cookie.get("domain", "")
        if not domain:
            continue
        prefix = "#HttpOnly_" if cookie.get("httpOnly") else ""
        expires = int(cookie.get("expires") or 0)
        lines.append("\t".join([
            prefix + domain,
            "TRUE" if domain.startswith(".") else "FALSE",
            cookie.get("path") or "/",
            "TRUE" if cookie.get("secure") else "FALSE",
            str(max(0, expires)),
            cookie.get("name", ""),
            cookie.get("value", ""),
        ]))
    return "\n".join(lines) + "\n"


def save_netscape(cookies, path) -> int:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(to_netscape(cookies), encoding="utf-8", newline="\n")
    return len(cookies)
