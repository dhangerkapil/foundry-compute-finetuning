<#
.SYNOPSIS
Create a clean customer folder with a lossless data archive and a size report.
.EXAMPLE
pwsh -File scripts/export-customer-copy.ps1 -Destination outputs/customer-copy
#>
[CmdletBinding()]
param(
    [string] $Destination = '',
    [string] $Python = '',
    [string] $Revision = '',
    [string] $PngProofMatrix = '',
    [string] $PngProofSha256 = ''
)
$ErrorActionPreference = 'Stop'
$sourceRoot = Split-Path -Parent $PSScriptRoot
if ([string]::IsNullOrWhiteSpace($Python)) {
    $localPython = Join-Path $sourceRoot '.venv/Scripts/python.exe'
    if (-not (Test-Path -LiteralPath $localPython -PathType Leaf)) {
        $localPython = Join-Path $sourceRoot '.venv/bin/python'
    }
    $Python = if (Test-Path -LiteralPath $localPython -PathType Leaf) { $localPython } else { 'python' }
}
if ([string]::IsNullOrWhiteSpace($Destination)) {
    $Destination = Join-Path $sourceRoot 'outputs/customer-copy'
}
$exportArguments = @((Join-Path $PSScriptRoot 'customer_copy.py'), 'export', '--source', $sourceRoot, '--destination', $Destination)
if (-not [string]::IsNullOrWhiteSpace($Revision)) {
    $exportArguments += @('--revision', $Revision)
}
$hasPngMatrix = -not [string]::IsNullOrWhiteSpace($PngProofMatrix)
$hasPngHash = -not [string]::IsNullOrWhiteSpace($PngProofSha256)
if ($hasPngMatrix -xor $hasPngHash) {
    throw 'Supply both -PngProofMatrix and -PngProofSha256 for the optional proved PNG fallback.'
}
if ($hasPngMatrix) {
    $exportArguments += @('--png-proof-matrix', $PngProofMatrix, '--png-proof-sha256', $PngProofSha256.ToLowerInvariant())
}
& $Python @exportArguments
if ($LASTEXITCODE -ne 0) {
    throw "Customer export failed (exit $LASTEXITCODE). Existing destinations are never overwritten."
}
