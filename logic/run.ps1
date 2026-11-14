# run.ps1 -- build the Zig layer if needed, then run every layer.
#   ./run.ps1 [depth]
$env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' +
            [Environment]::GetEnvironmentVariable('Path', 'User')
$here = $PSScriptRoot
$depth = if ($args.Count) { $args[0] } else { 3 }

$dll = Join-Path $here 'zig\bugs.dll'
if (-not (Test-Path $dll)) {
    Write-Output '== building the Zig bug layer =='
    Push-Location (Join-Path $here 'zig')
    zig build-lib -dynamic -O ReleaseSafe bugs.zig
    Pop-Location
}

$log = Join-Path $here 'out\events.log'
Remove-Item $log -ErrorAction SilentlyContinue

# Go collector in the background: follows the log while Julia writes it.
$collector = Start-Job -ArgumentList (Join-Path $here 'collector'), $env:Path {
    param($dir, $path)
    $env:Path = $path
    Set-Location $dir
    go run . -log ..\out\events.log -follow 2>&1
}

Write-Output '== Julia =='
julia (Join-Path $here 'bubbles.jl') $depth

Write-Output "`n== radix model =="
julia (Join-Path $here 'radix.jl')

Write-Output "`n== truth in time =="
julia (Join-Path $here 'truth.jl')

Write-Output "`n== fit to the snapshots (+ component logs) =="
julia (Join-Path $here 'fit.jl')

Write-Output "`n== flow: sparse memory, renormalization, groups =="
julia (Join-Path $here 'flow.jl')

Write-Output "`n== relations: per-group renormalization as functions =="
julia (Join-Path $here 'relations.jl')

Write-Output "`n== chains: memory bound by bugs =="
julia (Join-Path $here 'chains.jl')

Write-Output "`n== Go collector (background) =="
Receive-Job $collector -Wait -AutoRemoveJob

Write-Output "`n== bugs as compiled code (marshal) =="
python (Join-Path $here 'bugcode.py')

Write-Output "`n== Qiskit carrier =="
python (Join-Path $here 'carrier.py')
