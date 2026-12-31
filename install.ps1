# Adds the watcher to Windows startup and starts it now.
param([string]$StartupDir = [Environment]::GetFolderPath('Startup'), [switch]$NoStart)
$ErrorActionPreference = 'Stop'
foreach ($c in 'claude', 'wt') { if (-not (Get-Command $c -ErrorAction SilentlyContinue)) { throw "$c was not found in PATH" } }
$exe = & python -c 'import sys; print(sys.executable)'
$pyw = Join-Path (Split-Path $exe) 'pythonw.exe'
if (-not (Test-Path $pyw)) { throw "pythonw.exe was not found next to $exe" }
$app = Join-Path $PSScriptRoot 'claude_tabs.py'
$link = (New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path $StartupDir 'Claude tabs.lnk'))
$link.TargetPath = $pyw; $link.Arguments = "`"$app`" login"; $link.WorkingDirectory = $PSScriptRoot; $link.Save()
if (-not $NoStart) { Start-Process $pyw -ArgumentList "`"$app`" watch" -WorkingDirectory $PSScriptRoot }
Write-Host 'Installed. Open chats are now remembered and will come back after the next sign-in.'
