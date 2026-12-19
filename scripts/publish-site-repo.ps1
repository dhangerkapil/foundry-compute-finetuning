<#
.SYNOPSIS
Publish the customer export (with the docs site) to the private GitHub repository as a clean, history-free tree.
.DESCRIPTION
1. Runs the allowlist export (scripts/export-customer-copy.ps1) to a fresh folder under outputs/.
2. Restores its lossless archive, so every notebook and script is a plain file the site and GitHub can link to.
3. Drops the delivery-only archive files, adds a publish .gitignore, and relabels build-history names
   (scripts/relabel_publish.mjs, recorded in PUBLISHED-COPY.json).
4. Runs the fail-closed confidentiality scan (scripts/scan_publish.mjs). Private terms (tenant and account
   names) are read from the git-ignored file outputs/publish-terms.txt, and the build environment's internal
   names and private-preview names from internal/publish-private.json (never exported), so the terms are never
   published. Step 3 removes those private names from every text file first, and records each change; a page
   screenshot that shows one is swapped for a reviewed copy with the name painted over. Every published image is
   then read with OCR (scripts/ocr_check_images.ps1), because text checks cannot see words drawn in pixels.
5. Mirrors the tree into a separate export working copy and commits it there. With -Push it pushes main.
.EXAMPLE
pwsh -File scripts/publish-site-repo.ps1 -Build -Push
#>
[CmdletBinding()]
param(
    [string] $ExportRepo = '',
    [string] $Remote = 'https://github.com/dhangerkapil/foundry-compute-finetuning.git',
    [string] $Stage = '',
    [string] $Message = 'Publish the workshop and its docs site',
    [switch] $Build,
    [switch] $Push
)
$ErrorActionPreference = 'Stop'
$sourceRoot = Split-Path -Parent $PSScriptRoot
if (-not $ExportRepo) { $ExportRepo = Join-Path (Split-Path -Parent $sourceRoot) 'foundry-compute-finetuning-export' }
# Absolute paths up front: robocopy's /XD and git -C must never see a relative path (F758).
$cwd = (Get-Location).ProviderPath
$ExportRepo = [IO.Path]::GetFullPath($ExportRepo, $cwd).TrimEnd('\', '/')
if ($Stage) { $Stage = [IO.Path]::GetFullPath($Stage, $cwd).TrimEnd('\', '/') }
$sourceFull = [IO.Path]::GetFullPath($sourceRoot).TrimEnd('\', '/')
function Test-PathOverlap([string] $a, [string] $b) {
    # True when a and b are the same folder or one contains the other (F767: /MIR into an ancestor deletes the source).
    $sep = [IO.Path]::DirectorySeparatorChar
    $cmp = [StringComparison]::OrdinalIgnoreCase
    return $a.Equals($b, $cmp) -or $a.StartsWith($b + $sep, $cmp) -or $b.StartsWith($a + $sep, $cmp)
}
if (Test-PathOverlap $ExportRepo $sourceFull) {
    throw "-ExportRepo '$ExportRepo' overlaps the build repository '$sourceFull' (same folder, inside it, or containing it). Use a separate sibling folder. Nothing was published."
}
if ($Stage -and (Test-PathOverlap $Stage $sourceFull)) {
    # The stage is rewritten in place (F770/F771). Inside the build repository, only a folder under outputs/ is allowed.
    $outputsDir = Join-Path $sourceFull 'outputs'
    if (-not $Stage.StartsWith($outputsDir + [IO.Path]::DirectorySeparatorChar, [StringComparison]::OrdinalIgnoreCase)) {
        throw "-Stage '$Stage' is the build repository '$sourceFull', contains it, or is inside it outside outputs/. Use a folder under outputs/ or outside the repository. Nothing was published."
    }
}
if ($Stage -and (Test-PathOverlap $ExportRepo $Stage)) {
    throw "-ExportRepo '$ExportRepo' overlaps -Stage '$Stage'. Use separate folders. Nothing was published."
}
function Assert-ExportRepoTop([string] $step) {
    # An empty prefix means $ExportRepo is the top of the repository git found; its own .git rules out a parent repo.
    $prefix = git -C $ExportRepo rev-parse --show-prefix 2>$null
    if ($LASTEXITCODE -ne 0 -or $prefix -or -not (Test-Path -LiteralPath (Join-Path $ExportRepo '.git'))) {
        throw "Before $step, '$ExportRepo' is not the top of its own git repository. Nothing was committed or pushed."
    }
}
$python = Join-Path $sourceRoot '.venv/Scripts/python.exe'
if (-not (Test-Path $python)) { $python = 'python' }

if (-not $Stage) {
    $Stage = Join-Path $sourceRoot ("outputs/site-export-" + (Get-Date -Format 'yyyyMMdd-HHmmss'))
    # One archive stage from the committed revision. The 40 MB cap is the zip delivery budget, not a
    # repository limit, so a too_large export is accepted here and restored to plain files.
    & $python (Join-Path $PSScriptRoot 'customer_copy.py') export --source $sourceRoot --destination $Stage --revision HEAD --archive-stage 0
    $status = if (Test-Path (Join-Path $Stage 'CUSTOMER-COPY.json')) { (Get-Content (Join-Path $Stage 'CUSTOMER-COPY.json') -Raw | ConvertFrom-Json).status } else { '' }
    if ($status -notin 'complete', 'too_large') { throw "Export failed (exit $LASTEXITCODE, status '$status')." }
    & $python (Join-Path $Stage 'scripts/customer_copy.py') restore --root $Stage --allow-over-budget
    if ($LASTEXITCODE -ne 0) { throw "Restore failed (exit $LASTEXITCODE)." }
}

# The GitHub tree holds plain files; the archive, its index and the restore preface are delivery-only.
foreach ($name in 'customer-data.tar.xz', 'CONTENTS.md', 'CUSTOMER-COPY.json') {
    $p = Join-Path $Stage $name
    if (Test-Path $p) { Remove-Item -LiteralPath $p -Force }
}
$readme = Join-Path $Stage 'README.md'
$text = Get-Content -LiteralPath $readme -Raw
if ($text.StartsWith('# Restore the workshop before opening its labs')) {
    $cut = $text.IndexOf("`n---`n")
    if ($cut -gt 0) { Set-Content -LiteralPath $readme -Value $text.Substring($cut + 5).TrimStart() -NoNewline -Encoding utf8 }
}
@(
    'node_modules/', 'site/build/', 'site/docs/', 'site/.docusaurus/', '.venv/', '.env', 'outputs/',
    '__pycache__/', '*.pyc', '.ipynb_checkpoints/', 'customer-copy-provenance/'
) | Set-Content -LiteralPath (Join-Path $Stage '.gitignore') -Encoding utf8
# Evidence manifests and frozen evaluation plans hash raw bytes, and one frozen source is CRLF on purpose.
# Store and check out every file byte for byte, whatever core.autocrlf says on the committing or cloning machine.
@(
    '# Evidence manifests and frozen evaluation plans hash files byte for byte.',
    '# Keep every file exactly as committed on every platform.',
    '* -text'
) | Set-Content -LiteralPath (Join-Path $Stage '.gitattributes') -Encoding utf8
$provenance = Join-Path $Stage 'customer-copy-provenance'
if (Test-Path $provenance) { Remove-Item -LiteralPath $provenance -Recurse -Force }
# Labelled originals ship only in the customer delivery archive. Say so instead of linking a missing file.
foreach ($md in Get-ChildItem -LiteralPath $Stage -Recurse -File -Filter '*.md' | Where-Object { $_.FullName -notmatch '[\\/](node_modules|site)[\\/]' }) {
    $body = [IO.File]::ReadAllText($md.FullName)
    if ($body -notmatch 'customer-copy-provenance/') { continue }
    $body = [regex]::Replace($body, '\[([^\]]+)\]\(\s*<?[^)\s>]*customer-copy-provenance/[^)\s>]*>?\s*\)', '$1 (kept in the customer delivery archive, not in this repository)')
    [IO.File]::WriteAllText($md.FullName, $body, [Text.UTF8Encoding]::new($false))
}
foreach ($leftover in Get-ChildItem -LiteralPath $Stage -Recurse -Force -Directory -Filter '__pycache__') {
    Remove-Item -LiteralPath $leftover.FullName -Recurse -Force
}
# Build-history names (the coordination tool, the review agents, the owner, unpublished note paths) get
# neutral labels, recorded per file with source and published SHA-256 in PUBLISHED-COPY.json, code
# included. Every non-guide file another published file cites by hash stays byte-identical, so frozen
# bindings still verify; cited customer guides publish cleaned and are recorded under rebound.
# Private names (the build environment's internal names and a private-preview service's internal name) are
# then removed from every text file, cited ones included, and recorded under redacted. They are listed only in
# internal/publish-private.json, which is never exported; without it nothing may be published.
$privateNames = Join-Path $sourceRoot 'internal/publish-private.json'
if (-not (Test-Path -LiteralPath $privateNames)) { throw 'internal/publish-private.json is missing, so private names cannot be removed. Nothing was published.' }
& node (Join-Path $PSScriptRoot 'relabel_publish.mjs') $Stage --source $sourceRoot --private $privateNames
if ($LASTEXITCODE -ne 0) { throw 'Relabel failed. Nothing was published.' }

# The documented round-2 scorecard rebuild reads the sealed-v2 captures, which the export excludes
# (sealed evaluation items never ship). So it runs on the source repository, which must match the
# exported revision for every input it reads, with the source's own harness, and its output must
# equal both the source scorecard and the staged scorecard byte for byte (scoped_report.py is pinned
# in AGREEMENT_TESTS, so the relabel never changes it). The temporary output sits beside the scorecard so its
# relative links match; the receipt goes to the git-ignored outputs/.
$rebuild = 'evidence/round2/.rebuild-check.md'
$dirty = git -C $sourceRoot status --porcelain --untracked-files=no -- evidence/round2 labs/round2 harness/fsi_ft data/packs
if ($LASTEXITCODE -ne 0 -or $dirty) { throw "The round-2 rebuild inputs differ from the committed revision: $($dirty -join '; '). Nothing was published." }
Push-Location $sourceRoot
$savedPath = $env:PYTHONPATH; $savedNoPyc = $env:PYTHONDONTWRITEBYTECODE; $env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTHONPATH = "$(Join-Path $sourceRoot 'harness');$sourceRoot"
try {
    $imported = & $python -c "import fsi_ft, labs.round2.scoped_report as r; print(fsi_ft.__file__); print(r.__file__)"
    $outside = @($imported | Where-Object { -not ([IO.Path]::GetFullPath($_)).StartsWith($sourceFull + [IO.Path]::DirectorySeparatorChar, [StringComparison]::OrdinalIgnoreCase) })
    if ($LASTEXITCODE -ne 0 -or $outside.Count -gt 0 -or @($imported).Count -ne 2) { throw "The rebuild check would import code from outside the source repository: $($imported -join '; '). Nothing was published." }
    Write-Host "Rebuild check imports from the source repository: $($imported -join '; ')"
    & $python -m labs.round2.scoped_report --bundle 'evidence/round2/o20-report-bundle.json' --output $rebuild
    if ($LASTEXITCODE -ne 0) { throw 'The documented round-2 scorecard rebuild failed on the source repository. Nothing was published.' }
    $rebuilt = [IO.File]::ReadAllText((Join-Path $sourceRoot $rebuild)).Replace($rebuild, 'evidence/round2/scorecard.md')
    $sourceCard = [IO.File]::ReadAllText((Join-Path $sourceRoot 'evidence/round2/scorecard.md'))
    $stageCard = [IO.File]::ReadAllText((Join-Path $Stage 'evidence/round2/scorecard.md'))
    if ($rebuilt -ne $sourceCard) { throw 'Rebuilt round-2 scorecard differs from the committed one. Nothing was published.' }
    if ($stageCard -ne $sourceCard) { throw 'The staged round-2 scorecard differs from the rebuilt one. Nothing was published.' }
    $cardSha = (Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $Stage 'evidence/round2/scorecard.md')).Hash.ToLowerInvariant()
    $receiptDir = Join-Path $sourceRoot 'outputs/publish-receipts'
    New-Item -ItemType Directory -Force $receiptDir | Out-Null
    [ordered]@{
        check = 'round-2 scorecard rebuilt on the source repository before publish'
        source_head = (git -C $sourceRoot rev-parse HEAD)
        bundle = 'evidence/round2/o20-report-bundle.json'
        scorecard_sha256 = $cardSha
        stage_scorecard_identical = $true
        at = (Get-Date).ToUniversalTime().ToString('o')
    } | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $receiptDir ("o20-rebuild-" + (Get-Date -Format 'yyyyMMdd-HHmmss') + '.json')) -Encoding utf8
    Write-Host "Round-2 scorecard rebuilt from the source repository: byte-identical to the committed and staged copies ($cardSha)."
} finally {
    Remove-Item -LiteralPath (Join-Path $sourceRoot $rebuild) -Force -ErrorAction SilentlyContinue
    $env:PYTHONPATH = $savedPath; $env:PYTHONDONTWRITEBYTECODE = $savedNoPyc
    Pop-Location
}

# Working-repo screenshots never ship (the exporter excludes them; this is the second gate).
if (Test-Path (Join-Path $Stage 'evidence/site')) { throw 'evidence/site is in the stage. Nothing was published.' }
& node (Join-Path $PSScriptRoot 'scan_publish.mjs') --self-test
if ($LASTEXITCODE -ne 0) { throw 'Scanner self-test failed. Nothing was published.' }

$terms = Join-Path $sourceRoot 'outputs/publish-terms.txt'
$scanArgs = @((Join-Path $PSScriptRoot 'scan_publish.mjs'), $Stage, '--private', $privateNames)
if (Test-Path $terms) { $scanArgs += @('--extra-terms', $terms) }
& node @scanArgs
if ($LASTEXITCODE -ne 0) { throw 'Confidentiality scan failed. Nothing was published.' }
# Text checks cannot read words drawn in images, such as page screenshots, so every published image is read with OCR.
& powershell.exe -NoProfile -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot 'ocr_check_images.ps1') -Root $Stage -Private $privateNames
if ($LASTEXITCODE -ne 0) { throw 'An image in the stage shows a private name. Nothing was published.' }
& node (Join-Path $PSScriptRoot 'check-repo-links.mjs') $Stage
if ($LASTEXITCODE -ne 0) { throw 'Repository link check failed. Nothing was published.' }

$big = Get-ChildItem -LiteralPath $Stage -Recurse -File | Where-Object Length -gt 50MB
if ($big) { throw "Files over 50 MB cannot be pushed: $($big.FullName -join ', ')" }

if (-not (Test-Path (Join-Path $ExportRepo '.git'))) {
    New-Item -ItemType Directory -Force $ExportRepo | Out-Null
    git -C $ExportRepo init -b main | Out-Null
    git -C $ExportRepo remote add origin $Remote
}
Assert-ExportRepoTop 'the mirror'
if ($Push) {
    # Only the reviewed release may reach public main: refuse a local branch that is ahead of or apart from origin/main.
    git -C $ExportRepo fetch -q origin
    if ($LASTEXITCODE -ne 0) { throw 'git fetch failed in the export working copy. Nothing was published.' }
    # Fail closed (F1122): the tracking ref must resolve, the checkout must be main, and HEAD and local main must both
    # equal origin/main. The verified start SHA is kept so the push sends exactly the commit made on top of it.
    $remoteHead = git -C $ExportRepo rev-parse -q --verify refs/remotes/origin/main 2>$null
    if (-not $remoteHead) { throw 'origin/main does not resolve in the export working copy. Nothing was published.' }
    $branch = git -C $ExportRepo symbolic-ref -q --short HEAD 2>$null
    if ($branch -ne 'main') { throw "The export working copy is on '$branch', not main. Nothing was published." }
    $localHead = git -C $ExportRepo rev-parse -q --verify HEAD 2>$null
    $localMain = git -C $ExportRepo rev-parse -q --verify refs/heads/main 2>$null
    if ($localHead -ne $remoteHead -or $localMain -ne $remoteHead) {
        throw "The export working copy's HEAD ($localHead) or main ($localMain) is not origin/main ($remoteHead). Nothing was published."
    }
    $startSha = $remoteHead
}
git -C $ExportRepo config core.autocrlf false
# Evidence paths exceed 260 characters; without this git add fails on Windows.
git -C $ExportRepo config core.longpaths true
# Mirror the staged tree; the export working copy keeps only its own .git.
robocopy $Stage $ExportRepo /MIR /XD (Join-Path $ExportRepo '.git') (Join-Path $Stage 'site/node_modules') /NFL /NDL /NJH /NJS /NP | Out-Null
if ($LASTEXITCODE -ge 8) { throw "robocopy failed ($LASTEXITCODE)." }

# A push always ships a built, link-checked and scanned site: the rendered pages are scanned, not only their sources.
if ($Push) { $Build = $true }
if ($Build) {
    Push-Location (Join-Path $ExportRepo 'site')
    try {
        if (Test-Path 'package-lock.json') { npm ci --no-audit --no-fund } else { npm install --no-audit --no-fund }
        if ($LASTEXITCODE -ne 0) { throw 'npm install failed.' }
        npm run build
        if ($LASTEXITCODE -ne 0) { throw 'Site build failed.' }
        node scripts/check-built-links.mjs build
        if ($LASTEXITCODE -ne 0) { throw 'Built-site link check failed.' }
    } finally { Pop-Location }
    & node (Join-Path $PSScriptRoot 'scan_publish.mjs') (Join-Path $ExportRepo 'site/build') '--private' $privateNames @(if (Test-Path $terms) { '--extra-terms', $terms })
    if ($LASTEXITCODE -ne 0) { throw 'Confidentiality scan of the built site failed. Nothing was published.' }
    & node (Join-Path $PSScriptRoot 'check-repo-links.mjs') $ExportRepo (Join-Path $ExportRepo 'site/build')
    if ($LASTEXITCODE -ne 0) { throw 'A GitHub link in the built site targets a file that is not in the export. Nothing was published.' }
}

Assert-ExportRepoTop 'git add'
git -C $ExportRepo add -A
if ($LASTEXITCODE -ne 0) { throw 'git add failed in the export working copy. Nothing was published.' }
git -C $ExportRepo diff --cached --quiet
if ($LASTEXITCODE -eq 0) {
    Write-Host 'Nothing new to commit.'
} else {
    git -C $ExportRepo -c user.name='Kapil Dhanger' -c user.email='dhangerkapil@users.noreply.github.com' commit -q -m $Message
    if ($LASTEXITCODE -ne 0) { throw 'git commit failed in the export working copy. Nothing was published.' }
}
if ($Push) {
    Assert-ExportRepoTop 'git push'
    $verified = git -C $ExportRepo rev-parse -q --verify HEAD
    $branch = git -C $ExportRepo symbolic-ref -q --short HEAD 2>$null
    if ($branch -ne 'main') { throw "The export working copy left main ('$branch'). Nothing was published." }
    if ($verified -ne $startSha) {
        $parent = git -C $ExportRepo rev-parse -q --verify "$verified^" 2>$null
        if ($parent -ne $startSha) { throw "The commit to push ($verified) is not a single commit on origin/main ($startSha). Nothing was published." }
    }
    # Push exactly the verified commit; no force, so a moved remote rejects it.
    git -C $ExportRepo push origin "${verified}:refs/heads/main"
    if ($LASTEXITCODE -ne 0) { throw 'Push failed.' }
}
Write-Host "Export working copy: $ExportRepo"
