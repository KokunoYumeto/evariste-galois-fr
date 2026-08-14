$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$python = (Get-Command python -ErrorAction Stop).Source
$pdftoppm = $env:PDFTOPPM_EXE
if (-not $pdftoppm) { $pdftoppm = (Get-Command pdftoppm.exe -ErrorAction Stop).Source }

$reader = Join-Path $root 'reader\00_GALOIS_1897_FR_CURRENT_LINKED_READER.pdf'
$workBuild = Join-Path $root 'work_build'
$structural = Join-Path $root 'evidence\READER_STRUCTURAL_QA.json'
$renderQa = Join-Path $root 'evidence\READER_RENDER_QA.json'
foreach ($target in @($reader, $workBuild, $structural, $renderQa)) {
  if (Test-Path -LiteralPath $target) { throw "Refusing to reuse existing target: $target" }
}

& $python (Join-Path $root 'build\build_galois_release.py')
if ($LASTEXITCODE -ne 0) { throw 'Reader build failed.' }
& $python (Join-Path $root 'build\qa_galois_reader.py')
if ($LASTEXITCODE -ne 0) { throw 'Reader structural QA failed.' }

$renderFinal = Join-Path $workBuild 'render_final'
$renderOriginal = Join-Path $workBuild 'render_original'
foreach ($target in @($renderFinal, $renderOriginal)) {
  if (Test-Path -LiteralPath $target) { throw "Refusing to reuse render target: $target" }
  New-Item -ItemType Directory -Path $target | Out-Null
}
& $pdftoppm -png -r 120 $reader (Join-Path $renderFinal 'page')
if ($LASTEXITCODE -ne 0) { throw 'Final-reader rendering failed.' }
& $pdftoppm -png -r 120 `
  (Join-Path $root 'source\diplomatic\GAL1897_1897_SOURCE_FAITHFUL_CANDIDATE_P13R_AUDIT_BUILD.pdf') `
  (Join-Path $renderOriginal 'page')
if ($LASTEXITCODE -ne 0) { throw 'Diplomatic-predecessor rendering failed.' }
& $python (Join-Path $root 'build\qa_galois_render.py')
if ($LASTEXITCODE -ne 0) { throw 'Reader render QA failed.' }
Write-Output 'PASS: fresh r2 reader, structural QA, and full render identity QA completed.'
