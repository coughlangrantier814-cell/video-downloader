# 视频下载器

*简体中文 | [English](README.en.md)*

> 粘贴链接 → 选画质 → 选文件夹 → 一键下载。一个干净、轻量、免安装的 Windows 视频下载小工具。

![视频下载器](assets/social-preview.png)

![Windows](https://img.shields.io/badge/Windows-10%2F11-0078D4?logo=windows&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![yt-dlp](https://img.shields.io/badge/yt--dlp-2026.11.23-4b5563)
![License](https://img.shields.io/badge/License-MIT-green)

| 浅色 | 暗夜黑 |
|---|---|
| ![浅色界面](assets/screenshot.png) | ![暗黑界面](assets/screenshot-dark.png) |

## ⬇️ 下载（Windows）

- **免安装版**：[下载 video-downloader-v1.3.0-win64.zip](https://github.com/coughlangrantier814-cell/video-downloader/releases/download/v1.3.0/video-downloader-v1.3.0-win64.zip)（约 60 MB）
- 全部版本：[Releases](https://github.com/coughlangrantier814-cell/video-downloader/releases)

解压后双击 `视频下载器.exe`。请保持文件夹完整：`_internal` 和 `ffmpeg.exe` 不能删除，也不要只把 exe 单独拖出来。压缩包内附带 `DISCLAIMER.md`、`COMPLIANCE.md`、`THIRD_PARTY_NOTICES.md`、`LICENSE` 和 `licenses/` 目录。

## ✨ 为什么用它

- **开箱即用**：免安装、不装依赖，ffmpeg 已内置，双击就能下
- **支持 1000+ 网站**：基于 yt-dlp，内置 1751 个提取器（YouTube、B 站、抖音、TikTok、微博、小红书等）
- **抖音免登录**：内置签名补丁（上游 PR #17826），直接粘贴链接就能下，不用 Cookies，不用登录
- **批量下载**：一行一个链接，排队下载；播放列表、字幕（如有）可选
- **画质任选**：最高画质（自动合并）/ 4K / 1080p / 720p / 480p / 仅音频 MP3 / M4A
- **实时进度**：进度、速度、大小、总进度一目了然，支持随时取消
- **直链多线程加速**：直链 mp4 等文件在服务器支持 Range 时自动多连接分段下载，并发数最高 16
- **保存位置随手选**：按钮、菜单、`Ctrl+O` 或双击路径框都能选；记住上次位置
- **千人千味的外观**：6 套主题 + 自定义 4 色（背景 / 卡片 / 文字 / 强调色），保存即生效
- **中英双语界面**：设置 → 界面语言，一键切换 简体中文 / English，实时生效
- **贴心细节**：完成后双击任务行直接播放；失败会给出原因和中文提示；日志可展开查看

## 🎨 外观主题

设置 → 界面主题，内置：经典浅色、暗夜黑、海洋蓝、森林绿、樱花粉、暖阳橙；也可以选「自定义」，点色块分别调整背景、卡片、文字和强调色。

![设置窗口](assets/settings.png)

## 🚀 快速开始

1. 下载解压上面的 zip；
2. 双击 `视频下载器.exe`；
3. 复制视频链接粘贴到窗口（一行一个，可批量）；
4. 选择画质和保存位置，点「开始下载」（快捷键 `Ctrl+Enter`）；
5. 完成后双击列表里的任务直接播放，或点「打开文件夹」。

常用快捷键：

| 操作 | 快捷键 |
|---|---|
| 开始下载 | `Ctrl+Enter` |
| 选择保存文件夹 | `Ctrl+O` |
| 粘贴链接 | `Ctrl+V`（或在窗口内点「粘贴」） |

## 🌐 支持的平台

不是「全平台」，但公开、非 DRM 的主流站点覆盖很广（取决于 yt-dlp 提取器）：

- **国内**：抖音、B 站、微博、小红书（视频笔记）、AcFun、西瓜、斗鱼/虎牙、搜狐、知乎、网易云 MV 等
- **国际**：YouTube、TikTok、Twitter/X、Instagram、Facebook、Vimeo、Twitch、Reddit、SoundCloud、Bandcamp、Archive.org、Dailymotion 等
- **直链**：直接 mp4 / m3u8 / webm 链接

不支持的边界：

- **DRM 加密内容**（Netflix、Disney+、HBO、Spotify、各视频站 VIP 独播等）——工具不做破解
- 目前没有提取器的站点（如快手、咪咕、芒果 TV）
- 抖音/小红书的图文笔记
- 私密账号、仅好友可见、需要会员权限的内容（除非提供 Cookies 且你有权限）

## 🧰 使用技巧

- **需要登录/人机验证**：设置 → 浏览器 Cookies，选择你已登录该网站的浏览器；部分新版 Chromium 浏览器（Edge 158+ 等）Cookie 加密较强，读不出来时可用代理或换浏览器登录
- **抖音提示 Fresh cookies**：先用内置补丁直接下；万一抖音又改接口，程序会引导临时关闭 Edge 读取访客 Cookies 并自动重试（读取成功后缓存；工具菜单可清除缓存）
- **代理**：设置 → 网络代理 填 `http://127.0.0.1:7890` 或 `7897`。注意程序里的代理是全局的，下国内视频建议留空，下 TikTok/YouTube 再填
- **TikTok 报 `IP address is blocked`**：换代理节点（机房 IP 容易被风控）
- **4K 看视频 CPU 100%**：这不是下载器的问题；若 4K 是 AV1 编码，老显卡（如 RTX 20 系）没有 AV1 硬解，只能 CPU 软解。看 1080p 或换支持 AV1 硬解的显卡即可
- **没有声音 / 合并失败**：确认 `ffmpeg.exe` 和 `视频下载器.exe` 在同一文件夹

## ❓ 常见问题

- **Windows 提示「已保护你的电脑」**：没有购买代码签名证书，点「更多信息 → 仍要运行」即可（源码公开可查）
- **杀软误报**：PyInstaller 打包的程序偶尔会被误报，可加入信任或自行从源码构建
- **某个网站突然不能下了**：视频站经常改版，需要更新 yt-dlp 内核（见下面「更新内核」）
- **为什么仓库里没有 exe**：二进制不放在 Git 仓库里，直接到 [Releases](https://github.com/coughlangrantier814-cell/video-downloader/releases) 下载

## 🔒 隐私与安全

- 不联网上报数据，无遥测；
- 配置保存在 `%APPDATA%\VideoDownloader\config.json`；
- Cookies 缓存（仅在你同意读取浏览器 Cookies 时生成）保存在 `%APPDATA%\VideoDownloader\cookies\`，本地保存，可随时在工具菜单「清除 Cookies 缓存」；
- 只有在弹窗确认后才会临时关闭 Edge 读取 Cookie 数据库（浏览器 Cookie 被占用时）；
- 仅下载你提供的链接；不处理 DRM，不绕过付费墙；请遵守目标网站条款与版权法规。

## 🛠 技术架构

- Python 3.12 + Tkinter 图形界面；主线程只跑事件循环，下载在线程池中执行，通过 `queue.Queue` 回传进度
- 内核：[yt-dlp](https://github.com/yt-dlp/yt-dlp) + 内置 `ffmpeg.exe`（合并、转码、抽音频）
- 抖音签名补丁：运行期 monkeypatch 上游 PR #17826（`x-secsdk-web-signature`），升级 yt-dlp 后若上游已修复会自动跳过
- 浏览器 Cookies：通过 DevTools 协议让浏览器自己解密并导出访客 Cookies（应对 Chromium App-Bound 加密）
- 打包：PyInstaller onedir，避免 onefile 每次启动解压到 `%TEMP%` 在中文路径/受限目录报错

### 目录

```
app.py               图形界面（Tkinter）、主题配色
core.py              下载内核封装（yt-dlp 选项、进度、错误提示）
i18n.py              中英双语翻译表（简体中文 / English）
yt_patches.py        抖音签名补丁（上游 PR #17826）
browser_cookies.py   通过 CDP 读取浏览器 Cookies
build.ps1            一键打包
update.ps1           更新 yt-dlp 内核并重新打包
requirements.txt     开发依赖
使用说明.txt          随包发布的用户说明
assets/              图标与截图
tools/               开发自检脚本
```

## 💻 开发运行

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python app.py
```

开发模式下 `core.find_ffmpeg()` 会使用 `imageio-ffmpeg` 自带的 ffmpeg；打包后使用 exe 同目录的 `ffmpeg.exe`。

## 📦 打包

```powershell
powershell -ExecutionPolicy Bypass -File build.ps1
```

产物：`dist\视频下载器\`（exe + `_internal` + `ffmpeg.exe` + `使用说明.txt`）。

> 采用 PyInstaller **onedir** 模式，而不是 onefile：onefile 每次启动都要把约 60MB 解压到 `%TEMP%`，在受限目录会报 “Could not create temporary directory!”；onedir 启动更快也更稳。分发时保持整个文件夹完整。

## 🔄 更新内核

视频网站改版后需要更新 yt-dlp：

```powershell
.venv\Scripts\python -m pip install -U yt-dlp
powershell -ExecutionPolicy Bypass -File build.ps1
```

或直接运行 `update.ps1`。

## 📝 更新日志

- **v1.3.0**：直链媒体文件支持多线程 Range 分段下载（分片并发数最高 16，默认 4）；保留 HLS/DASH 分片并发下载
- **v1.2.0**：新增中英双语界面（设置 → 界面语言 一键切换，实时生效），新增英文界面截图与 `README.en.md` 持续同步
- **v1.1.1**：新增完整免责声明（`DISCLAIMER.md`）、合规性说明（`COMPLIANCE.md`）与第三方许可声明（`THIRD_PARTY_NOTICES.md` + `licenses/`）；新增 MIT 项目许可证；「关于」窗口显示合规提示；打包自动附带全部文档
- **v1.1.0**：新增 6 套主题与自定义配色（实时生效）；加强配置校验、URL 协议过滤、Cookies 读取并发保护；修复帮助文档路径；完善 README
- **v1.0.0**：首个版本——批量下载、画质选择、内置 ffmpeg、抖音签名补丁、浏览器 Cookies、代理设置

## ⚖️ 免责声明与合规性说明

**使用前请阅读完整文档：**

- [DISCLAIMER.md](DISCLAIMER.md) —— 免责声明（项目性质、合法使用范围、禁止行为、无担保、责任限制、侵权投诉）
- [COMPLIANCE.md](COMPLIANCE.md) —— 合规性说明（使用者义务清单、功能边界、隐私数据处理、第三方许可、内容投诉）
- [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) —— 第三方组件与许可证（FFmpeg GPLv3、yt-dlp Unlicense、websocket-client Apache-2.0 等）
- [LICENSE](LICENSE) —— 本项目 MIT 许可证；`licenses/` 为第三方许可证原文

要点：

- 本项目是**中立的技术工具**，与任何视频平台无关联、无授权、无背书；不托管、不分发视频内容。
- **仅用于下载你有权保存的内容**（自有内容、公有领域、开放许可、获授权内容，或法律/平台条款允许保存的内容）。
- **禁止**：侵权传播、绕过 DRM/付费墙/会员权限、批量爬取滥用、违法违规内容、使用他人账号/Cookies、商业转售未授权内容。
- 自动化下载可能违反部分平台条款并导致账号风险，由使用者自行承担；请遵守当地法律法规和平台服务条款。
- 软件按「现状」提供，不附带任何明示或默示担保；在法律允许范围内，作者与贡献者不对使用或无法使用本软件造成的损失负责。
- 无遥测；配置和 Cookies 缓存仅保存在本地，Cookies 缓存为明文，可在「工具 → 清除 Cookies 缓存」删除。
- 本工具不处理 DRM、不绕过付费墙；本说明不构成法律意见。

## 📄 许可证

本项目自身代码采用 MIT 许可证（见 [LICENSE](LICENSE)）。随包附带的第三方组件适用各自许可证：FFmpeg 为 GPLv3（源码获取说明见 [licenses/SOURCE-OFFER.txt](licenses/SOURCE-OFFER.txt)），yt-dlp 为 Unlicense，websocket-client 为 Apache-2.0。分发或再分发时请保留 `LICENSE`、`DISCLAIMER.md`、`COMPLIANCE.md`、`THIRD_PARTY_NOTICES.md` 与 `licenses/` 目录。

如果这个小工具帮到你，欢迎点个 ⭐ Star，或提 Issue / PR 一起完善！
