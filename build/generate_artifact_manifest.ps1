$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$manifest = Join-Path $root 'evidence\ARTIFACT_SHA256.tsv'
$rows = [System.Collections.Generic.List[string]]::new()
$rows.Add("relative_path`tbytes`tsha256")
$files = Get-ChildItem -LiteralPath $root -Recurse -File -Force | Where-Object {
  $relative = [IO.Path]::GetRelativePath($root, $_.FullName).Replace('/', '\')
  ($relative -ne 'evidence\ARTIFACT_SHA256.tsv') -and
  ($relative -notmatch '^(?:\.git|work_build|__pycache__)(?:\\|$)')
} | Sort-Object FullName
foreach ($file in $files) {
  $relative = [IO.Path]::GetRelativePath($root, $file.FullName).Replace('\', '/')
  $hash = (Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash
  $rows.Add("$relative`t$($file.Length)`t$hash")
}
[IO.File]::WriteAllLines($manifest, $rows, [Text.UTF8Encoding]::new($false))
Write-Output "WROTE $($files.Count) manifest rows to $manifest"
