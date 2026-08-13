$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$python = (Get-Command python -ErrorAction Stop).Source

& $python (Join-Path $root 'build\build_galois_release.py')
if ($LASTEXITCODE -ne 0) { throw 'Reader build failed.' }
& $python (Join-Path $root 'build\qa_galois_reader.py')
if ($LASTEXITCODE -ne 0) { throw 'Reader structural QA failed.' }

$pdftoppm = $env:PDFTOPPM_EXE
if (-not $pdftoppm) {
  $pdftoppm = (Get-Command pdftoppm.exe -ErrorAction Stop).Source
}
$renderFinal = Join-Path $root 'work_build\render_final'
$renderOriginal = Join-Path $root 'work_build\render_original'
foreach ($target in @($renderFinal, $renderOriginal)) {
  $resolvedRoot = [IO.Path]::GetFullPath($root).TrimEnd('\') + '\'
  $resolvedTarget = [IO.Path]::GetFullPath($target)
  if (-not $resolvedTarget.StartsWith($resolvedRoot, [StringComparison]::OrdinalIgnoreCase)) {
    throw "Unsafe render target outside repository: $resolvedTarget"
  }
  if (Test-Path -LiteralPath $target) { Remove-Item -LiteralPath $target -Recurse -Force }
  New-Item -ItemType Directory -Path $target | Out-Null
}

& $pdftoppm -png -r 120 `
  (Join-Path $root 'reader\00_GALOIS_1897_FR_CURRENT_LINKED_READER.pdf') `
  (Join-Path $renderFinal 'page')
if ($LASTEXITCODE -ne 0) { throw 'Final-reader rendering failed.' }
& $pdftoppm -png -r 120 `
  (Join-Path $root 'source\diplomatic\GAL1897_1897_SOURCE_FAITHFUL_CANDIDATE_P13R_AUDIT_BUILD.pdf') `
  (Join-Path $renderOriginal 'page')
if ($LASTEXITCODE -ne 0) { throw 'Diplomatic-predecessor rendering failed.' }
& $python (Join-Path $root 'build\qa_galois_render.py')
if ($LASTEXITCODE -ne 0) { throw 'Reader render QA failed.' }

Write-Output 'PASS: reader build, structural QA, full render, and pixel-identity QA completed.'

