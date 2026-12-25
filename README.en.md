# Video Downloader

*[简体中文](README.md) | English*

> Paste a link → pick quality → pick a folder → download. A clean, lightweight, portable Windows video downloader.

![Video Downloader](assets/social-preview.png)

![Windows](https://img.shields.io/badge/Windows-10%2F11-0078D4?logo=windows&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![yt-dlp](https://img.shields.io/badge/yt--dlp-2026.11.23-4b5563)
![License](https://img.shields.io/badge/License-MIT-green)

![English UI](assets/screenshot-en.png)

| Light | Dark |
|---|---|
| ![Light theme](assets/screenshot.png) | ![Dark theme](assets/screenshot-dark.png) |

## ⬇️ Download (Windows)

- **Portable build**: [Download video-downloader-v1.3.0-win64.zip](https://github.com/coughlangrantier814-cell/video-downloader/releases/download/v1.3.0/video-downloader-v1.3.0-win64.zip) (~60 MB)
- All versions: [Releases](https://github.com/coughlangrantier814-cell/video-downloader/releases)

Unzip and double-click `视频下载器.exe`. The UI supports **English and Simplified Chinese** — switch anytime in Settings → Language. Keep the whole folder together: do not delete `_internal` or `ffmpeg.exe`, and do not move the exe out on its own. The archive includes `DISCLAIMER.md`, `COMPLIANCE.md`, `THIRD_PARTY_NOTICES.md`, `LICENSE`, and the `licenses/` folder.

## ✨ Why use it

- **Zero setup**: no installation, no extra dependencies; ffmpeg is bundled, so it works right after unzipping
- **1000+ sites**: powered by yt-dlp with 1751 extractors (YouTube, Bilibili, Douyin, TikTok, Weibo, Xiaohongshu, etc.)
- **Douyin without login**: built-in signature patch (upstream PR #17826) gets public videos without cookies or login
- **Batch downloads**: one link per line, queued downloads; optional playlist and subtitle download
- **Quality control**: best (auto-merge) / 4K / 1080p / 720p / 480p / audio-only MP3 / M4A
- **Live progress**: speed, size, and overall progress with one-click cancel
- **Multi-connection direct downloads**: direct media URLs (mp4, etc.) are split into parallel Range requests when the server supports it (up to 16 connections)
- **Choose your folder**: button, menu, `Ctrl+O`, or double-click the path box; remembers the last folder
- **Custom look**: 6 themes plus custom 4-color palette (background / card / text / accent), applied instantly
- **Bilingual UI**: English / Simplified Chinese, switch in Settings → Language, applied instantly
- **Small touches**: double-click a finished row to play the file; readable error hints; expandable log

## 🎨 Themes

Settings → Theme: Classic Light, Midnight Dark, Ocean Blue, Forest Green, Sakura Pink, Sunset Orange, or Custom (pick background, card, text, and accent color swatches).

![Settings window](assets/settings-en.png)

## 🚀 Quick start

1. Download and unzip the zip above;
2. Double-click `视频下载器.exe`;
3. Copy a video URL and paste it into the window (one per line for batches);
4. Pick quality and output folder, then click the start button (or press `Ctrl+Enter`);
5. When done, double-click the task row to play the file, or open the output folder.

| Action | Shortcut |
|---|---|
| Start download | `Ctrl+Enter` |
| Choose output folder | `Ctrl+O` |
| Paste links | `Ctrl+V` (or use the paste button in the window) |

## 🌐 Supported sites

Not literally "everything", but broad coverage for public, non-DRM sites (depends on yt-dlp extractors):

- **China**: Douyin, Bilibili, Weibo, Xiaohongshu (video notes), AcFun, Xigua, Douyu/Huya, Sohu, Zhihu, NetEase Cloud MV, etc.
- **International**: YouTube, TikTok, Twitter/X, Instagram, Facebook, Vimeo, Twitch, Reddit, SoundCloud, Bandcamp, Archive.org, Dailymotion, etc.
- **Direct links**: plain mp4 / m3u8 / webm URLs

Known limits:

- **DRM-protected content** (Netflix, Disney+, HBO, Spotify, VIP-only streams) — this tool does not bypass DRM
- Sites without an extractor right now (e.g., Kuaishou, Migu, Mango TV)
- Douyin/Xiaohongshu image posts
- Private accounts, friends-only or membership content (unless you provide cookies for content you have access to)

## 🧰 Tips

- **Login / CAPTCHA required**: Settings → Browser cookies, pick a browser where you are logged in. Some newer Chromium versions (Edge 158+, etc.) encrypt cookies strongly; if reading fails, try a proxy or another browser.
- **Douyin "Fresh cookies"**: the built-in patch usually handles it; if Douyin changes its API again, the app will offer to temporarily close Edge and read visitor cookies, then retry and cache them. Clear the cache from the Tools menu.
- **Proxy**: Settings → Network proxy, e.g. `http://127.0.0.1:7890` or `7897`. The app's proxy is global: leave it empty for domestic sites and use it for TikTok/YouTube.
- **TikTok `IP address is blocked`**: try another proxy node (datacenter IPs are often flagged).
- **4K playback at 100% CPU**: not a downloader issue. If the 4K stream is AV1, older GPUs (e.g., RTX 20 series) lack AV1 hardware decoding and fall back to CPU decoding. Watching 1080p or using a GPU with AV1 decoding avoids it.
- **No audio / merge failed**: make sure `ffmpeg.exe` is in the same folder as `视频下载器.exe`.

## ❓ FAQ

- **Windows SmartScreen warning**: the exe is unsigned; click "More info → Run anyway" (source is public).
- **Antivirus false positive**: PyInstaller apps are occasionally flagged; allow it or build from source.
- **A site suddenly stopped working**: sites change often; update the yt-dlp engine (see "Updating the engine" below).
- **Why is there no exe in the repo?** Binaries are not stored in Git; download from [Releases](https://github.com/coughlangrantier814-cell/video-downloader/releases).

## 🔒 Privacy & security

- No telemetry, no phone-home;
- Config is stored at `%APPDATA%\VideoDownloader\config.json`;
- Cookie cache (only created when you agree to read browser cookies) is stored locally at `%APPDATA%\VideoDownloader\cookies\`; delete it anytime via Tools → Clear cookie cache;
- The app only closes Edge (after confirmation) when the cookie database is locked and cookies are needed;
- Downloads only URLs you provide; no DRM bypass or paywall circumvention; comply with each site's terms and copyright law.

## 🛠 Architecture

- Python 3.12 + Tkinter; the UI thread only runs the event loop, downloads run on a worker thread and report progress through `queue.Queue`
- Engine: [yt-dlp](https://github.com/yt-dlp/yt-dlp) + bundled `ffmpeg.exe` (merge, transcode, extract audio)
- Douyin signature patch: runtime monkeypatch of upstream PR #17826 (`x-secsdk-web-signature`); skipped automatically if upstream fixes it after an upgrade
- Browser cookies: DevTools protocol lets the browser decrypt and export visitor cookies itself (works around Chromium App-Bound encryption)
- Packaging: PyInstaller onedir (no extraction to `%TEMP%` at startup, avoiding issues in Chinese/restricted paths)

### Layout

```
app.py               GUI (Tkinter), themes and colors
core.py              Download engine wrapper (yt-dlp options, progress, error hints)
i18n.py              English / Chinese translation table
yt_patches.py        Douyin signature patch (upstream PR #17826)
browser_cookies.py   Read browser cookies via CDP
build.ps1            One-command build
update.ps1           Update yt-dlp and rebuild
requirements.txt     Dev dependencies
使用说明.txt          User manual shipped with the app
assets/              Icon and screenshots
tools/               Developer self-check scripts
```

## 💻 Development

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python app.py
```

In dev mode `core.find_ffmpeg()` uses ffmpeg from `imageio-ffmpeg`; the packaged build uses `ffmpeg.exe` next to the exe.

## 📦 Build

```powershell
powershell -ExecutionPolicy Bypass -File build.ps1
```

Output: `dist\视频下载器\` (`视频下载器.exe` + `_internal` + `ffmpeg.exe` + docs).

> The build uses PyInstaller **onedir**, not onefile: onefile extracts ~60MB to `%TEMP%` on every launch and fails in restricted directories ("Could not create temporary directory!"). onedir starts faster and is more reliable. Keep the whole folder when distributing.

## 🔄 Updating the engine

When a site changes:

```powershell
.venv\Scripts\python -m pip install -U yt-dlp
powershell -ExecutionPolicy Bypass -File build.ps1
```

Or run `update.ps1`.

## 📝 Changelog

- **v1.3.0**: multi-connection Range downloading for direct media files (concurrency up to 16, default 4); HLS/DASH fragment concurrency kept
- **v1.2.0**: bilingual UI (English / Simplified Chinese), switchable in Settings → Language with instant apply; English screenshots and README
- **v1.1.1**: added full disclaimer (`DISCLAIMER.md`), compliance statement (`COMPLIANCE.md`), third-party notices (`THIRD_PARTY_NOTICES.md` + `licenses/`), MIT license, compliance hint in the About dialog; build now bundles all docs
- **v1.1.0**: 6 themes + custom colors (live), config validation, URL scheme filtering, cookie-read concurrency guard, help path fix, README improvements
- **v1.0.0**: first release — batch download, quality selection, bundled ffmpeg, Douyin patch, browser cookies, proxy settings

## ⚖️ Disclaimer & compliance

**Please read the full documents before use:**

- [DISCLAIMER.md](DISCLAIMER.md) — disclaimer (nature of the project, permitted use, prohibited conduct, no warranty, liability limits, takedown)
- [COMPLIANCE.md](COMPLIANCE.md) — compliance statement (user checklist, feature boundaries, privacy, third-party licenses, complaints)
- [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) — third-party components and licenses (FFmpeg GPLv3, yt-dlp Unlicense, websocket-client Apache-2.0, etc.)
- [LICENSE](LICENSE) — MIT for this project; `licenses/` holds third-party license texts

Key points (the full documents above are in Chinese; this is a summary):

- This is a **neutral technical tool**, not affiliated with, authorized by, or endorsed by any video platform; it does not host or distribute video content.
- **Only download content you have the right to save** (your own, public domain, open-licensed, authorized content, or content allowed by law/site terms).
- **Prohibited**: copyright infringement, bypassing DRM/paywalls/membership restrictions, mass scraping abuse, illegal content, using others' accounts/cookies, reselling unauthorized content.
- Automated downloads may violate some platform terms and lead to account risk, borne by the user; follow local law and platform terms.
- Provided "as is", without warranties; authors/contributors are not liable for losses from use or inability to use, to the extent permitted by law.
- No telemetry; config and cookie cache stay local; cookie cache is plaintext and can be cleared via Tools → Clear cookie cache.
- No DRM bypass or paywall circumvention; this is not legal advice.

## 📄 License

This project's own code is MIT-licensed (see [LICENSE](LICENSE)). Bundled third-party components keep their own licenses: FFmpeg is GPLv3 (source offer: [licenses/SOURCE-OFFER.txt](licenses/SOURCE-OFFER.txt)), yt-dlp is Unlicense, websocket-client is Apache-2.0. When redistributing, keep `LICENSE`, `DISCLAIMER.md`, `COMPLIANCE.md`, `THIRD_PARTY_NOTICES.md`, and `licenses/`.

If this little tool helps you, consider a ⭐ Star or open an Issue / PR!
