<#
.SYNOPSIS
Runs the AI pipeline on this Windows computer instead of GitHub Actions
(pipeline/README.md, "Running on your computer").

.DESCRIPTION
1. Clones the repo into -Dir (default %USERPROFILE%\backpapers-pipeline, outside OneDrive) unless
   it is already there. The scheduled runs work only in that clone, never in this folder.
2. Creates the clone's .venv with the same Python as this repo's .venv and installs requirements.txt.
3. Copies .env (Alpaca keys) and data\cache (downloaded prices) from this repo if the clone has none.
4. Registers the Task Scheduler task "Backpapers pipeline": `python -m pipeline cycle` every
   -EveryHours hours in a hidden console, while you are logged in. A run missed while the computer
   was off or asleep starts as soon as it is back. -Backlog N adds up to N backlog papers to every
   run (default 0: new papers only).

Run it again to change -EveryHours or -Backlog. Remove the task with:
    Unregister-ScheduledTask -TaskName "Backpapers pipeline" -Confirm:$false

.EXAMPLE
powershell -ExecutionPolicy Bypass -File pipeline\local_setup.ps1
powershell -ExecutionPolicy Bypass -File pipeline\local_setup.ps1 -Backlog 10
#>
param(
    [string]$Dir = (Join-Path $env:USERPROFILE "backpapers-pipeline"),
    [ValidateRange(1, 24)][int]$EveryHours = 4,
    [ValidateRange(0, 1000)][int]$Backlog = 0
)
$ErrorActionPreference = "Stop"
$repo = Split-Path $PSScriptRoot -Parent
$taskName = "Backpapers pipeline"

if (-not (Test-Path (Join-Path $Dir ".git"))) {
    $url = (git -C $repo remote get-url origin).Trim()
    Write-Host "cloning $url into $Dir"
    git clone -q $url $Dir
    if ($LASTEXITCODE -ne 0) { throw "git clone failed" }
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
$cacheSrc = Join-Path $repo "data\cache"
$cacheDst = Join-Path $Dir "data\cache"
if ((Test-Path $cacheSrc) -and -not (Test-Path $cacheDst)) {
    New-Item -ItemType Directory -Force (Split-Path $cacheDst) | Out-Null
    Copy-Item $cacheSrc $cacheDst -Recurse
    Write-Host "copied data\cache (downloaded prices)"
}

$arguments = "--headless `"$py`" -m pipeline cycle"
if ($Backlog -gt 0) { $arguments += " --backlog $Backlog" }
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
