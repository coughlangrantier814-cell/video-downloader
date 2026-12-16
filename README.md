# 视频下载器

Windows 桌面视频下载工具：粘贴链接 → 选画质 → 下载。基于 [yt-dlp](https://github.com/yt-dlp/yt-dlp) + Tkinter，打包为免安装目录（双击 exe 即用）。

![界面预览](assets/screenshot.png)

## 下载（Windows）

- **免安装版**：到 [Releases](https://github.com/coughlangrantier814-cell/video-downloader/releases/latest) 下载 `video-downloader-v1.0.0-win64.zip`
- 解压后双击 `视频下载器.exe`；请保持文件夹完整（`_internal` 和 `ffmpeg.exe` 不能删）

## 功能

- 粘贴即下，支持一行一个链接批量下载
- 画质选择：最高画质（自动合并）/ 4K / 1080p / 720p / 480p / 仅音频 MP3 / M4A
- 播放列表、字幕（如有）可选下载
- 实时进度、速度、大小、总体进度，支持取消
- 浏览器 Cookies（应对登录/人机验证）、HTTP 代理、分片并发数设置
- 抖音等需要访客 Cookies 的站点：内置抖音签名补丁（上游 PR #17826），无需 Cookies 直接下载；万一仍失败会自动读取浏览器访客 Cookies 并缓存
- 完成后双击任务行直接播放文件
- 配置记忆：`%APPDATA%\VideoDownloader\config.json`

## 目录

```
app.py           界面（Tkinter）
core.py          下载内核封装（yt-dlp 选项、进度、错误提示）
yt_patches.py    抖音签名补丁（上游 PR #17826，运行期 monkeypatch，升级 yt-dlp 不丢）
browser_cookies.py  通过 DevTools 协议从浏览器读 Cookies（绕开 App-Bound 加密）
使用说明.txt      随包发布的用户说明
assets/app.ico   图标
tools/make_icon.py       生成图标
tools/_capture.py        截图自检（PrintWindow）
tools/_ui_harness.py     界面流程自检脚手架
build.ps1        一键打包
```

## 开发运行

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install yt-dlp imageio-ffmpeg pillow pyinstaller websocket-client
.venv\Scripts\python app.py
```

开发模式下 `core.find_ffmpeg()` 会使用 `imageio-ffmpeg` 自带的 ffmpeg；打包后使用 exe 同目录的 `ffmpeg.exe`。

## 打包

```powershell
powershell -ExecutionPolicy Bypass -File build.ps1
```

产物：`dist\视频下载器\`（exe + `_internal` + ffmpeg.exe + 使用说明.txt）。

> 采用 PyInstaller onedir 模式，而不是 onefile：onefile 每次启动都要把
> 60MB 释放到 `%TEMP%`，在受限目录里会报 “Could not create temporary directory!”，
> 中文路径下也踩过坑。onedir 不释放临时文件，启动更快、更稳。
> 分发时保持整个文件夹完整，不要单独移动 exe。

## 更新内核

视频网站改版后需要更新 yt-dlp：

```powershell
.venv\Scripts\python -m pip install -U yt-dlp
powershell -ExecutionPolicy Bypass -File build.ps1
```

## 说明

- 不处理 DRM 内容，仅下载公开可获取的视频。
- 请遵守目标网站条款与版权规定。
