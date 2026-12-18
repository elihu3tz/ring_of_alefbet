# deploy.ps1 - push pardes/src to Apps Script and update the orchard-app web app
# Run in PowerShell 7:  pwsh -File .\deploy.ps1
# Safe: backs up the current Apps Script code, shows the diff, and pushes only after you type y.
$ErrorActionPreference = 'Stop'
$ScriptId = '1A1DBCe9JjFRMQAAQXGj7WGznPPYy8acaOnf6DlQLHDff4VMCEP1Pjiye'
$Dir      = Join-Path $env:USERPROFILE 'pardes'
$DepName  = 'orchard-app'

function Step($t) { Write-Host "`n===== $t =====" -ForegroundColor Cyan }

Step '1. TOOLS'
foreach ($t in 'git','clasp') {
  if (-not (Get-Command $t -ErrorAction SilentlyContinue)) { Write-Warning "$t is missing. Install it and run again."; return }
}
clasp --version

Step '2. CODE FROM GITHUB'
if (-not (Test-Path (Join-Path $Dir '.git'))) { Write-Warning "No repo at $Dir. Run setup.cmd first."; return }
Set-Location $Dir
git pull --ff-only
if ($LASTEXITCODE -ne 0) { Write-Warning 'git pull failed. Fix it and run again.'; return }
if (-not (Test-Path 'src\Code.gs')) { Write-Warning 'src\Code.gs is missing.'; return }

$claspFile = Join-Path $Dir '.clasp.json'
if (-not (Test-Path $claspFile)) {
  @{ scriptId = $ScriptId; rootDir = 'src' } | ConvertTo-Json | Set-Content $claspFile -Encoding UTF8
  Write-Host 'Created .clasp.json'
}
$cfg = Get-Content $claspFile -Raw | ConvertFrom-Json
if ($cfg.scriptId -ne $ScriptId) { Write-Warning ".clasp.json points to $($cfg.scriptId), not the orchard project. Stopping."; return }

Step '3. BACKUP OF WHAT IS IN APPS SCRIPT NOW'
$stamp  = Get-Date -Format 'yyyyMMdd-HHmmss'
$backup = Join-Path $env:USERPROFILE "pardes-backup\$stamp"
New-Item -ItemType Directory -Path $backup -Force | Out-Null
@{ scriptId = $ScriptId; rootDir = '.' } | ConvertTo-Json | Set-Content (Join-Path $backup '.clasp.json') -Encoding UTF8
Push-Location $backup
clasp pull
$pullOk = $LASTEXITCODE -eq 0
Pop-Location
if (-not $pullOk) { Write-Warning 'clasp pull failed (run clasp login?). Nothing was pushed.'; return }
Write-Host "Backup saved to $backup"

Step '4. DIFFERENCES (backup -> src)'
git --no-pager diff --no-index --stat -- "$backup" "$Dir\src"
git --no-pager diff --no-index -- "$backup" "$Dir\src" | Select-Object -First 200
$ans = Read-Host "`nPush src to Apps Script and replace what is there? (y/n)"
if ($ans -ne 'y') { Write-Host 'Stopped. Nothing was pushed.'; return }

Step '5. PUSH'
clasp push --force
if ($LASTEXITCODE -ne 0) { Write-Warning 'clasp push failed.'; return }

Step '6. DEPLOY'
$list = clasp list-deployments 2>&1 | Out-String
$dep  = ($list -split "`n" | Where-Object { $_ -match $DepName } | Select-Object -First 1) -replace '^\s*-\s*','' -split '\s+' | Select-Object -First 1
if ($dep) { clasp deploy --deploymentId $dep --description $DepName }
else {
  clasp deploy --description $DepName
  $list = clasp list-deployments 2>&1 | Out-String
  $dep  = ($list -split "`n" | Where-Object { $_ -match $DepName } | Select-Object -First 1) -replace '^\s*-\s*','' -split '\s+' | Select-Object -First 1
}
if (-not $dep) { Write-Warning 'Deployment not found. Run: clasp list-deployments'; return }
Write-Host "`nAll deployments:"; Write-Host $list
$url = "https://script.google.com/macros/s/$dep/exec"
Write-Host "`nAPP URL: $url" -ForegroundColor Green
Start-Process $url
