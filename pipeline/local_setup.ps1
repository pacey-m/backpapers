<#
.SYNOPSIS
Runs the AI pipeline on this Windows computer instead of GitHub Actions
(pipeline/README.md, "Running on your computer").

.DESCRIPTION
Normally started by `python -m pipeline host pc` (pipeline/host.py), which also turns GitHub's
automatic runs off; `python -m pipeline host github` removes the tasks again.

1. Clones the repo into -Dir (default %USERPROFILE%\backpapers-pipeline, outside OneDrive) unless
   it is already there, and pulls it. The scheduled runs work only in that clone, never in this folder.
   The private data vault (backpapers-data, next to this repo) is cloned next to it the same way.
2. Creates the clone's .venv with the same Python as this repo's .venv and installs requirements.txt.
3. Copies .env (Alpaca keys), data\cache (downloaded prices) and data\runs-cache (finished
   backtests) from this repo if the clone has none.
4. Registers the Task Scheduler task "Backpapers pipeline": `python -m pipeline cycle` every
   -EveryHours hours in a hidden console, while you are logged in. A run missed while the computer
   was off or asleep starts as soon as it is back. -Backlog N adds up to N backlog papers to every
   run (default 0: new papers only); -MaxMinutes M starts no paper after M minutes.
5. With -Daily, also "Backpapers daily": `python -m pipeline daily` (track.py, commit, push) on
   weekdays at 22:30 UTC in local time, after the US close.

Run it again to change the settings. Remove the tasks with `python -m pipeline host github`, or:
    Unregister-ScheduledTask -TaskName "Backpapers pipeline" -Confirm:$false

.EXAMPLE
powershell -ExecutionPolicy Bypass -File pipeline\local_setup.ps1
powershell -ExecutionPolicy Bypass -File pipeline\local_setup.ps1 -EveryHours 1 -Backlog 100 -MaxMinutes 50 -Daily
#>
param(
    [string]$Dir = (Join-Path $env:USERPROFILE "backpapers-pipeline"),
    [ValidateRange(1, 24)][int]$EveryHours = 4,
    [ValidateRange(0, 1000)][int]$Backlog = 0,
    [ValidateRange(0, 1440)][int]$MaxMinutes = 0,
    [switch]$Daily
)
$ErrorActionPreference = "Stop"
$repo = Split-Path $PSScriptRoot -Parent
$taskName = "Backpapers pipeline"

if (-not (Test-Path (Join-Path $Dir ".git"))) {
    $url = (git -C $repo remote get-url origin).Trim()
    Write-Host "cloning $url into $Dir"
    git clone -q $url $Dir
    if ($LASTEXITCODE -ne 0) { throw "git clone failed" }
} else {
    # Take GitHub's version as it is: main's history was rewritten on 2026-12-24 (1.8 GB of old results
    # removed), so an older clone cannot be pulled. Its old state stays on the branch "before-setup".
    git -C $Dir fetch -q origin
    if ($LASTEXITCODE -ne 0) { throw "git fetch in $Dir failed" }
    git -C $Dir branch -f before-setup HEAD
    git -C $Dir checkout -q -f -B main origin/main
    if ($LASTEXITCODE -ne 0) { throw "git checkout in $Dir failed" }
}

# The private data vault (futures prices): the engine looks for it next to the repo folder.
$vaultSrc = Join-Path (Split-Path $repo -Parent) "backpapers-data"
$vaultDst = Join-Path (Split-Path $Dir -Parent) "backpapers-data"
if ((Test-Path (Join-Path $vaultSrc ".git")) -and -not (Test-Path (Join-Path $vaultDst ".git"))) {
    $vurl = (git -C $vaultSrc remote get-url origin).Trim()
    Write-Host "cloning the data vault into $vaultDst"
    git clone -q $vurl $vaultDst
    if ($LASTEXITCODE -ne 0) { throw "git clone of the data vault failed" }
}

$py = Join-Path $Dir ".venv\Scripts\python.exe"
if (-not (Test-Path $py)) {
    $base = "python"
    $cfg = Join-Path $repo ".venv\pyvenv.cfg"
    if (Test-Path $cfg) {
        $m = Select-String -Path $cfg -Pattern '^executable\s*=\s*(.+)$' | Select-Object -First 1
        if ($m) { $base = $m.Matches[0].Groups[1].Value.Trim() }
    }
    Write-Host "creating $Dir\.venv with $base"
    & $base -m venv (Join-Path $Dir ".venv")
    if ($LASTEXITCODE -ne 0) { throw "python -m venv failed" }
}
Write-Host "installing requirements"
& $py -m pip install -q -r (Join-Path $Dir "requirements.txt")
if ($LASTEXITCODE -ne 0) { throw "pip install failed" }

$envSrc = Join-Path $repo ".env"
$envDst = Join-Path $Dir ".env"
if ((Test-Path $envSrc) -and -not (Test-Path $envDst)) {
    Copy-Item $envSrc $envDst
    Write-Host "copied .env (Alpaca keys)"
}
foreach ($sub in "data\cache", "data\runs-cache") {
    $src = Join-Path $repo $sub
    $dst = Join-Path $Dir $sub
    if ((Test-Path $src) -and -not (Test-Path $dst)) {
        New-Item -ItemType Directory -Force (Split-Path $dst) | Out-Null
        Copy-Item $src $dst -Recurse
        Write-Host "copied $sub"
    }
}

$arguments = "--headless `"$py`" -m pipeline cycle"
if ($Backlog -gt 0) { $arguments += " --backlog $Backlog" }
if ($MaxMinutes -gt 0) { $arguments += " --max-minutes $MaxMinutes" }
$conhost = Join-Path $env:SystemRoot "System32\conhost.exe"
$action = New-ScheduledTaskAction -Execute $conhost -Argument $arguments -WorkingDirectory $Dir
$triggers = @(for ($h = 1; $h -lt 25; $h += $EveryHours) {
    New-ScheduledTaskTrigger -Daily -At ([datetime]::Today.AddHours($h % 24))
})
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
    -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Hours 23)
$user = [Security.Principal.WindowsIdentity]::GetCurrent().Name
$principal = New-ScheduledTaskPrincipal -UserId $user -LogonType Interactive
Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $triggers -Settings $settings `
    -Principal $principal -Description "Backpapers: python -m pipeline cycle in $Dir (see pipeline/README.md)" `
    -Force | Out-Null

$times = ($triggers | ForEach-Object { ([datetime]$_.StartBoundary).ToString("HH:mm") }) -join ", "
Write-Host "registered task '$taskName': $times every day" `
    $(if ($Backlog -gt 0) { "(new papers, then up to $Backlog backlog papers per run)" } else { "(new papers only)" })
Write-Host "logs: $Dir\logs\pipeline-<date>.log"

if ($Daily) {
    $dailyName = "Backpapers daily"
    $at = [datetime]::SpecifyKind([datetime]::UtcNow.Date.AddHours(22.5), [DateTimeKind]::Utc).ToLocalTime()
    $dailyAction = New-ScheduledTaskAction -Execute $conhost -Argument "--headless `"$py`" -m pipeline daily" `
        -WorkingDirectory $Dir
    $dailyTrigger = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Monday, Tuesday, Wednesday, Thursday, Friday `
        -At ([datetime]::Today.Add($at.TimeOfDay))
    Register-ScheduledTask -TaskName $dailyName -Action $dailyAction -Trigger $dailyTrigger -Settings $settings `
        -Principal $principal -Description "Backpapers: python -m pipeline daily in $Dir (track.py, commit, push)" `
        -Force | Out-Null
    Write-Host "registered task '$dailyName': weekdays at $($at.ToString('HH:mm')) (22:30 UTC)"
}
