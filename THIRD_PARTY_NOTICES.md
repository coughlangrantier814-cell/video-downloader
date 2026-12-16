# 第三方组件声明 / Third-Party Notices

本项目包含或使用了以下第三方开源组件。各组件版权归其各自作者所有，并适用其各自许可证。

| 组件 | 版本 | 许可证 | 获取地址 | 说明 |
|---|---|---|---|---|
| FFmpeg（`ffmpeg.exe`） | 9.0.2 essentials build（gyan.dev） | **GPLv3**（`--enable-gpl --enable-version3`） | https://ffmpeg.org/ 、https://www.gyan.dev/ffmpeg/builds/ | 随包附带未修改二进制；许可证全文 `licenses/GPL-3.0.txt`；源码获取见 `licenses/SOURCE-OFFER.txt` |
| yt-dlp | 2026.11.23 | Unlicense | https://github.com/yt-dlp/yt-dlp | 下载内核；`licenses/UNLICENSE.txt` |
| websocket-client | 1.9.2 | Apache-2.0 | https://github.com/websocket-client/websocket-client | 浏览器 Cookies 读取（CDP）；`licenses/Apache-2.0.txt` |
| Python | 3.12.14 | PSF License | https://docs.python.org/3/license.html | 运行环境；打包时内嵌 |
| Tcl / Tk | 8.6 | Tcl/Tk License（BSD 风格） | https://www.tcl.tk/software/tcltk/license.html | Tkinter GUI 运行库；打包时内嵌 |
| PyInstaller | 6.22.3 | GPLv2-or-later（含 bootloader 例外条款，允许分发打包的非自由程序） | https://pyinstaller.org/ | 打包工具；启动器内嵌于 exe |
| imageio-ffmpeg | 0.8.1 | BSD-2-Clause | https://github.com/imageio/imageio-ffmpeg | 仅构建时用于提供 ffmpeg 二进制 |
| setuptools | 内嵌 | MIT | https://github.com/pypa/setuptools | 随 yt-dlp 资源被收集 |

> 注：FFmpeg 为高度集成的 GPLv3 构建，包含 libx264、libx265 等 GPL 库。若你重新分发本软件压缩包，请保留本文件和 `licenses/` 目录，并确保满足 GPLv3 的源码提供义务。
>
> 本文件不构成法律意见。各许可证文本以 `licenses/` 目录中的原文为准。
