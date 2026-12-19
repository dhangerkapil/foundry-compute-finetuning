<#
.SYNOPSIS
Fail if a published image shows a private name.

.DESCRIPTION
Text checks cannot see words drawn in pixels, such as a page screenshot. This reads every PNG and JPEG under -Root
with the Windows OCR engine at twice its size (small page text is misread at its own size), in overlapping tiles,
and fails if a name from the private name list, or a common OCR misreading of the build-environment name, appears.
It prints only file names and counts, never the matched text. Runs under Windows PowerShell 5.1, which still
exposes the Windows Runtime OCR API.

.EXAMPLE
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/ocr_check_images.ps1 -Root <stage> -Private internal/publish-private.json
#>
param(
    [Parameter(Mandatory = $true)] [string] $Root,
    [Parameter(Mandatory = $true)] [string] $Private
)
$ErrorActionPreference = 'Stop'
$Root = (Get-Item -LiteralPath $Root).FullName
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Storage.StorageFile, Windows.Storage, ContentType = WindowsRuntime]
$null = [Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType = WindowsRuntime]
$null = [Windows.Graphics.Imaging.BitmapDecoder, Windows.Graphics, ContentType = WindowsRuntime]
$asTask = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]
function Await($op, $type) { $t = $asTask.MakeGenericMethod($type).Invoke($null, @($op)); $t.Wait(-1) | Out-Null; $t.Result }

$priv = Get-Content -LiteralPath $Private -Raw | ConvertFrom-Json
$patterns = New-Object System.Collections.Generic.List[regex]
foreach ($r in @($priv.scan.internal_env)) { $patterns.Add((New-Object regex($r.pattern, 'IgnoreCase'))) }
if ($priv.scan.rle_private) { $patterns.Add((New-Object regex($priv.scan.rle_private, 'IgnoreCase'))) }
# OCR swaps look-alike glyphs and sometimes splits a short token, so the build-environment token is also matched
# with common confusions and an optional space between its characters.
$confusions = @{ 'E' = 'E\u0395\u00A3\u20AC'; '7' = '7?'; '0' = '0O\u00D8'; 'O' = 'O0\u00D8'; '1' = '1lI|'; 'I' = 'I1l|'; 'l' = 'l1I|'; 'S' = 'S5$'; '5' = '5S'; 'B' = 'B8\u00DF'; '8' = '8B' }
$token = [string]$priv.build_environment.token
if ($token) {
    $parts = foreach ($ch in $token.ToCharArray()) { $c = [string]$ch; if ($confusions.ContainsKey($c)) { '[' + $confusions[$c] + ']' } else { [regex]::Escape($c) } }
    $patterns.Add((New-Object regex(('(?<![A-Za-z0-9])' + ($parts -join '\s?') + '(?![A-Za-z0-9])'), 'IgnoreCase')))
}

$engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages()
if (-not $engine) { throw 'The Windows OCR engine is not available, so images cannot be checked.' }
$max = [int][Windows.Media.Ocr.OcrEngine]::MaxImageDimension
# -Include is ignored with -LiteralPath in Windows PowerShell 5.1, so filter on the extension explicitly.
$images = @(Get-ChildItem -LiteralPath $Root -Recurse -File | Where-Object { $_.Extension -match '^\.(png|jpe?g)$' -and $_.FullName -notmatch '[\\/](node_modules|\.git)[\\/]' })
$flagged = @{}
$unreadable = @{}
foreach ($img in $images) {
  try {
    $file = Await ([Windows.Storage.StorageFile]::GetFileFromPathAsync($img.FullName)) ([Windows.Storage.StorageFile])
    $stream = Await ($file.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
    try {
        $decoder = Await ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)) ([Windows.Graphics.Imaging.BitmapDecoder])
        $w = [int]$decoder.PixelWidth; $h = [int]$decoder.PixelHeight
        $scale = if ($w * 2 -le $max) { 2 } else { 1 }
        $sw = $w * $scale; $sh = $h * $scale; $tile = [Math]::Min($max, 4600)
        for ($top = 0; $top -lt $sh; $top += $tile - 80) {
            $th = [Math]::Min($tile, $sh - $top)
            $tr = New-Object Windows.Graphics.Imaging.BitmapTransform
            $tr.ScaledWidth = [uint32]$sw; $tr.ScaledHeight = [uint32]$sh
            $tr.InterpolationMode = [Windows.Graphics.Imaging.BitmapInterpolationMode]::Fant
            $b = New-Object Windows.Graphics.Imaging.BitmapBounds
            $b.X = 0; $b.Y = [uint32]$top; $b.Width = [uint32]$sw; $b.Height = [uint32]$th
            $tr.Bounds = $b
            $bmp = Await ($decoder.GetSoftwareBitmapAsync([Windows.Graphics.Imaging.BitmapPixelFormat]::Bgra8, [Windows.Graphics.Imaging.BitmapAlphaMode]::Premultiplied, $tr, [Windows.Graphics.Imaging.ExifOrientationMode]::IgnoreExifOrientation, [Windows.Graphics.Imaging.ColorManagementMode]::DoNotColorManage)) ([Windows.Graphics.Imaging.SoftwareBitmap])
            $text = (Await ($engine.RecognizeAsync($bmp)) ([Windows.Media.Ocr.OcrResult])).Text
            $n = 0; foreach ($p in $patterns) { $n += $p.Matches($text).Count }
            if ($n) { $flagged[$img.FullName.Substring($Root.TrimEnd('\', '/').Length + 1)] = $n }
            if ($top + $th -ge $sh) { break }
        }
    } finally { $stream.Dispose() }
  } catch {
    $e = $_.Exception; while ($e.InnerException) { $e = $e.InnerException }
    $unreadable[$img.FullName.Substring($Root.TrimEnd('\', '/').Length + 1)] = $e.Message
  }
}
if ($unreadable.Count) {
    foreach ($k in ($unreadable.Keys | Sort-Object)) { Write-Host "Image could not be read: $k ($($unreadable[$k]))" }
}
if ($flagged.Count) {
    foreach ($k in ($flagged.Keys | Sort-Object)) { Write-Host "Image shows a private name: $k ($($flagged[$k]) matches)" }
    Write-Host "Image check FAILED: $($flagged.Count) of $($images.Count) images. Add a reviewed painted-over copy to image_redactions in the private name list."
    exit 1
}
if ($unreadable.Count) {
    Write-Host "Image check FAILED: $($unreadable.Count) of $($images.Count) images could not be read, so they were not checked."
    exit 1
}
Write-Host "Image check passed: $($images.Count) images read with OCR at twice their size; no private name found."
exit 0
