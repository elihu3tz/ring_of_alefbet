# chnk-runtime.ps1 | PowerShell 7.6 | runs elihu3tz-frame.R with Rscript. The R code must stay in its own .R file:
# pasted into PowerShell it is parsed as PowerShell (ParserError at `inherits = FALSE`).
$here  = if ($PSScriptRoot) { $PSScriptRoot } else { (Get-Location).Path }   # $PSScriptRoot is empty when pasted
$frame = Join-Path $here 'elihu3tz-frame.R'
$rs = Get-Command Rscript -ErrorAction SilentlyContinue
if (-not $rs) {   # R installs Rscript.exe here but does not add it to PATH
    $hit = Get-ChildItem "$env:ProgramFiles\R\R-*\bin\Rscript.exe" -ErrorAction SilentlyContinue |
           Sort-Object FullName -Descending | Select-Object -First 1
    if ($hit) { $rs = Get-Command $hit.FullName }
}
if (-not $rs) {
    'CHNK|clipy|elihu3tz|rscript|U|Rscript not found (PATH or Program Files\R); install R: winget install RProject.R'
} elseif (-not (Test-Path $frame)) {
    "CHNK|clipy|elihu3tz|frame|F|missing $frame"
} else {
    & $rs.Source --vanilla $frame
    "CHNK|clipy|elihu3tz|rscript|exit=$LASTEXITCODE|$($rs.Source)"
}
