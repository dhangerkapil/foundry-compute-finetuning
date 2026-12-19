param([ValidateSet('offline', 'fixture', 'readiness', 'smoke', 'notebook')][string]$Mode = 'offline')
$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent $PSScriptRoot
$agentbusPath = Join-Path $env:LOCALAPPDATA 'BuildCoordinator\bin\coordinator.cmd'
& $agentbusPath is-enabled $repoRoot
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
Set-Location -LiteralPath $repoRoot
$pythonPath = Join-Path $repoRoot '.venv\Scripts\python.exe'
switch ($Mode) {
    'offline' { & $pythonPath -m pytest harness/tests -q }
    'fixture' { & $pythonPath -m fsi_ft evidence --config harness/tests/fixtures/evidence/config.json --output evidence/fixture }
    'readiness' { & $pythonPath -m fsi_ft check-env --output evidence/t1-readiness.json }
    'smoke' { & $pythonPath setup/live_smoke.py }
    'notebook' { & $pythonPath setup/check_notebook.py }
}
exit $LASTEXITCODE
