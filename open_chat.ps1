param([string]$Id, [int]$Delay = 0)
if ($Delay) { Write-Host "Opening the chat in $Delay s..."; Start-Sleep $Delay }
claude --resume $Id
