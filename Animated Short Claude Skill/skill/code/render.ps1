# Windows version of render.command. Run from PowerShell:  .\render.ps1
# Checks -> pick the LIGHT (Lite / Full / Both) -> render on YOUR computer into out\.
Set-Location -LiteralPath $PSScriptRoot

if (-not (Get-Command node -ErrorAction SilentlyContinue)) {
  Write-Host "Install Node.js (LTS) from https://nodejs.org (or: winget install OpenJS.NodeJS.LTS), then run this again."
  Read-Host "Press Enter"; exit 1
}
if (-not (Test-Path "node_modules\remotion")) {
  Write-Host "First run: installing (a few minutes)..."
  npm install
  if ($LASTEXITCODE -ne 0) { Read-Host "npm install failed. Press Enter"; exit 1 }
}

$vids = @(Get-ChildItem -Path "src\videos" -Directory | Where-Object { $_.Name -match '^[0-9]' } | ForEach-Object { $_.Name })
if ($vids.Count -eq 0) { Write-Host "No videos found in src\videos (folders starting with a number)."; Read-Host "Press Enter"; exit 1 }
Write-Host "Videos:"
for ($i = 0; $i -lt $vids.Count; $i++) { Write-Host ("  {0}) {1}" -f ($i + 1), $vids[$i]) }
if ($vids.Count -eq 1) { $n = 1 } else { $n = [int](Read-Host "Which video?") }
$env:VIDEO = $vids[$n - 1]

Write-Host "== checks =="
npx tsx --tsconfig "src/videos/$env:VIDEO/tsconfig.json" src/engine/check/gates.ts
if ($LASTEXITCODE -ne 0) { Write-Host "CHECKS FAILED - send this window to Claude."; Read-Host "Press Enter"; exit 1 }

Write-Host "LIGHT:  1) Lite  (soft premium light + colour)   2) Full  (Lite + face shading + brush line weight)   3) Both (to compare)"
$lk = Read-Host "Choose 1, 2 or 3"
switch ($lk) { "2" { $looks = @("full") } "3" { $looks = @("lite", "full") } default { $looks = @("lite") } }

Write-Host "SIZE:  1) Preview (540x960, fast)   2) Full HD (1080x1920)"
$c = Read-Host "Choose 1 or 2"
if ($c -eq "2") { $comp = "Video"; $suf = "full" } else { $comp = "Preview"; $suf = "preview" }

New-Item -ItemType Directory -Force -Path "out" | Out-Null
foreach ($L in $looks) {
  $env:REMOTION_LOOK = $L
  $F = "out\$($env:VIDEO)_${L}_$suf.mp4"
  $k = 0
  while (Test-Path $F) { $k++; $F = "out\$($env:VIDEO)_${L}_${suf}_$k.mp4" }   # keep every render
  Write-Host "== rendering $F =="
  npx remotion render src/index.ts $comp $F --codec h264 --concurrency=2
  if ($LASTEXITCODE -eq 0) { Write-Host "Saved: $F" } else { Write-Host "Render failed for $L"; }
}
Invoke-Item "out"
Read-Host "Done. Press Enter to close"
