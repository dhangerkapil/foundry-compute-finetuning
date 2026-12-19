# Resume bounded durable jobs against one already committed absolute horizon.
# This monitor writes only ignored runtime state. It never creates a new plan.
$ErrorActionPreference = 'Stop'
$t83Repo = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..'))
$t83Bus = Join-Path $env:LOCALAPPDATA 'AgentBus/bin/agentbus.cmd'
& $t83Bus is-enabled $t83Repo
if ($LASTEXITCODE -ne 0) { exit 0 }
Set-Location -LiteralPath $t83Repo
$t83PlanPath = Join-Path $t83Repo 'evidence/round3/training-window-v2/plan.json'
$t83Plan = Get-Content -Raw -LiteralPath $t83PlanPath | ConvertFrom-Json
$t83Now = [DateTimeOffset]::UtcNow.ToUnixTimeSeconds()
if ($t83Plan.task -ne 'T83' -or $t83Plan.kind -ne 'fixed-training-window-v2') {
    throw 'The committed T83 window is missing or invalid.'
}
if ($t83Now -ge $t83Plan.final_until_epoch) {
    Write-Output 'Fixed T83 window ended; no relaunch and no renewal.'
    exit 0
}
$t83StatePath = Join-Path $t83Repo 'outputs/round3/training-window-v2/state.json'
if (Test-Path -LiteralPath $t83StatePath) {
    $t83State = Get-Content -Raw -LiteralPath $t83StatePath | ConvertFrom-Json
    if ($t83State.plan_sha256 -eq $t83Plan.plan_sha256 -and $t83State.status -eq 'all_terminal_collected') {
        Write-Output 'All exact T83 jobs have terminal receipts; no relaunch.'
        exit 0
    }
}
$t83JobsRaw = & $t83Bus tool list_jobs --as codex --arg task_id=T83
if ($LASTEXITCODE -ne 0) { throw 'Cannot verify existing durable owners.' }
$t83Jobs = ($t83JobsRaw -join "`n") | ConvertFrom-Json
$t83Command = '.venv\Scripts\python.exe -m labs.round3.training_window run'
foreach ($t83Job in $t83Jobs) {
    if ($t83Job.name -eq 't83-approved-training-window-v2' -and $t83Job.status -eq 'running') {
        Write-Output ('Durable T83 owner remains registered: ' + $t83Job.id)
        exit 0
    }
}
# The OS lock also protects against a slow launch or a manually resumed owner.
$t83OwnerRaw = & '.venv\Scripts\python.exe' -c 'from labs.round3.training_window import owner_alive; print(int(owner_alive()))'
if ($LASTEXITCODE -ne 0 -or ($t83OwnerRaw -join '').Trim() -ne '0') {
    Write-Output 'T83 owner lock is held or unconfirmed; no duplicate launch.'
    exit 0
}
$t83LaunchRaw = & $t83Bus tool start_job --as codex --arg task_id=T83 --arg name=t83-approved-training-window-v2 --arg ('command=' + $t83Command) --arg timeout_minutes=1440
if ($LASTEXITCODE -ne 0) { throw 'Durable T83 relaunch was not admitted; retry at the next monitor check.' }
$t83Launch = ($t83LaunchRaw -join "`n") | ConvertFrom-Json
if ($t83Launch.job_id -notmatch '^J[0-9]+$') { throw 'Durable relaunch has no recorded job ID.' }
$t83Record = @{ task='T83'; at=[DateTimeOffset]::UtcNow.ToString('o'); job_id=$t83Launch.job_id; plan_sha256=$t83Plan.plan_sha256; fixed_delete_by=$t83Plan.delete_by; deadline_renewed=$false }
$t83Log = Join-Path $t83Repo 'outputs/round3/training-window-v2/relaunches.jsonl'
Add-Content -LiteralPath $t83Log -Value ($t83Record | ConvertTo-Json -Compress) -Encoding utf8
Write-Output ('Resumed fixed T83 window in ' + $t83Launch.job_id)
