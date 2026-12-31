# Removes the startup shortcut and stops the watcher.
$link = Join-Path ([Environment]::GetFolderPath('Startup')) 'Claude tabs.lnk'
if (Test-Path $link) { Remove-Item $link }
Get-CimInstance Win32_Process | Where-Object { $_.Name -eq 'pythonw.exe' -and $_.CommandLine -like '*claude_tabs.py*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
Write-Host 'Uninstalled.'
