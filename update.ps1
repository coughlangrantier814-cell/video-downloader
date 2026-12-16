# 更新下载内核 yt-dlp 并重新打包
# 视频网站改版后，先跑这个脚本；产物在 dist\视频下载器\
$ErrorActionPreference = 'Stop'

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$python = Join-Path $root '.venv\Scripts\python.exe'
if (-not (Test-Path $python)) {
    throw "未找到 .venv，请先按 README 创建虚拟环境并安装依赖。"
}

& $python -m pip install --upgrade yt-dlp
if ($LASTEXITCODE -ne 0) { throw "更新 yt-dlp 失败" }

& powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $root 'build.ps1')
