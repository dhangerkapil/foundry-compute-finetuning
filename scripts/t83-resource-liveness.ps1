# Start only the committed Q80 resource lifecycle, with its unchanged horizon.
$ErrorActionPreference = 'Stop'
$t83Repo = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..'))
$t83Bus = Join-Path $env:LOCALAPPDATA 'BuildCoordinator/bin/coordinator.cmd'
& $t83Bus is-enabled $t83Repo
if ($LASTEXITCODE -ne 0) { exit 0 }
Set-Location -LiteralPath $t83Repo
& '.venv\Scripts\python.exe' 'scripts/t83_resource_liveness.py'
exit $LASTEXITCODE
