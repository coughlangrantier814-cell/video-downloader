# 一键打包：生成 dist\视频下载器\（免安装目录 + ffmpeg + 说明）
# 采用 onedir 模式：不释放临时文件，中文路径也能正常启动，启动更快。
$ErrorActionPreference = 'Stop'

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$python = Join-Path $root '.venv\Scripts\python.exe'
if (-not (Test-Path $python)) {
    throw "未找到 .venv，请先按 README 创建虚拟环境并安装依赖。"
}

& $python (Join-Path $root 'tools\make_icon.py')

$dist = Join-Path $root 'dist'
$appDir = Join-Path $dist '视频下载器'

Push-Location $root
try {
    & $python -m PyInstaller --noconfirm --clean --onedir --windowed `
        --name '视频下载器' `
        --icon (Join-Path $root 'assets\app.ico') `
        --add-data "$root\assets\app.ico;assets" `
        --collect-all yt_dlp `
        --exclude-module imageio_ffmpeg `
        --hidden-import websocket `
        (Join-Path $root 'app.py')
    if ($LASTEXITCODE -ne 0) { throw "PyInstaller 打包失败" }
} finally {
    Pop-Location
}

foreach ($doc in @('使用说明.txt', 'README.md', 'README.en.md', 'LICENSE', 'DISCLAIMER.md',
                   'COMPLIANCE.md', 'THIRD_PARTY_NOTICES.md')) {
    Copy-Item (Join-Path $root $doc) $appDir -Force
}
if (Test-Path (Join-Path $root 'licenses')) {
    Copy-Item (Join-Path $root 'licenses') $appDir -Recurse -Force
}
$ffmpeg = & $python -c "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())"
Copy-Item $ffmpeg (Join-Path $appDir 'ffmpeg.exe') -Force

Write-Host ""
Write-Host "打包完成：$appDir" -ForegroundColor Green
Get-ChildItem $appDir | Select-Object Name, @{n = 'MB'; e = { [math]::Round($_.Length / 1MB, 1) } }
