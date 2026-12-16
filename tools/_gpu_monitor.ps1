# 采样 CPU 与 GPU 引擎占用，用于判断 4K 视频是否走硬件解码。
$ErrorActionPreference = "SilentlyContinue"

$duration = 60
$outCsv = Join-Path $PSScriptRoot "gpu_monitor.csv"
$outTxt = Join-Path $PSScriptRoot "gpu_monitor.txt"

# 记录采样前的进程 CPU 时间，用于算增量
$startProc = @{}
Get-Process | ForEach-Object { $startProc[$_.Id] = @{ Name = $_.ProcessName; Cpu = $_.CPU } }

$rows = @()
$t0 = Get-Date

for ($i = 0; $i -lt $duration; $i++) {
    $cpuSample = Get-CimInstance Win32_PerfFormattedData_PerfOS_Processor -Filter "Name='_Total'"
    $engines = Get-CimInstance Win32_PerfFormattedData_GPUPerformanceCounters_GPUEngine

    $vd = 0.0; $d3 = 0.0; $copy = 0.0; $enc = 0.0
    $vdPids = @()
    foreach ($e in $engines) {
        $name = $e.Name
        $value = [double]$e.UtilizationPercentage
        if ($name -match "engtype_VideoDecode") { $vd += $value; if ($value -gt 0.5 -and $name -match "pid_(\d+)") { $vdPids += $matches[1] } }
        elseif ($name -match "engtype_3D") { $d3 += $value }
        elseif ($name -match "engtype_Copy") { $copy += $value }
        elseif ($name -match "engtype_VideoEncode") { $enc += $value }
    }

    $rows += [pscustomobject]@{
        Second   = [math]::Round(((Get-Date) - $t0).TotalSeconds, 1)
        CPU      = [double]$cpuSample.PercentProcessorTime
        VideoDec = [math]::Round($vd, 1)
        D3D      = [math]::Round($d3, 1)
        Copy     = [math]::Round($copy, 1)
        Encode   = [math]::Round($enc, 1)
        DecodePids = ($vdPids | Sort-Object -Unique) -join "|"
    }
    Start-Sleep -Milliseconds 850
}

$rows | Export-Csv -Path $outCsv -NoTypeInformation -Encoding UTF8

# 各进程 CPU 增量
$procDeltas = @()
$endProc = Get-Process
foreach ($p in $endProc) {
    if (-not $startProc.ContainsKey($p.Id)) { continue }
    $delta = [double]$p.CPU - [double]$startProc[$p.Id].Cpu
    if ($delta -gt 0.3) {
        $procDeltas += [pscustomobject]@{
            Process = $startProc[$p.Id].Name
            Pid     = $p.Id
            CpuSec  = [math]::Round($delta, 1)
        }
    }
}

$cpuValues = $rows | ForEach-Object { $_.CPU }
$vdValues = $rows | ForEach-Object { $_.VideoDec }
$summary = @()
$summary += "采样时长: $duration 秒 ($($rows.Count) 个采样点)"
$summary += ("CPU 平均: {0:N1}%  最高: {1:N1}%" -f ($cpuValues | Measure-Object -Average).Average, ($cpuValues | Measure-Object -Maximum).Maximum)
$summary += ("VideoDecode 平均: {0:N1}%  最高: {1:N1}%" -f ($vdValues | Measure-Object -Average).Average, ($vdValues | Measure-Object -Maximum).Maximum)
$summary += ("D3D 平均: {0:N1}%" -f (($rows | ForEach-Object { $_.D3D }) | Measure-Object -Average).Average)
$summary += ""
$summary += "CPU 增量前 8 的进程:"
$procDeltas | Sort-Object CpuSec -Descending | Select-Object -First 8 | ForEach-Object {
    $summary += ("  {0,-28} pid={1,-7} +{2:N1} 秒" -f $_.Process, $_.Pid, $_.CpuSec)
}
$summary | Set-Content -Path $outTxt -Encoding UTF8
$summary | Write-Output
