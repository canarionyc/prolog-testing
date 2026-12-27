# Lint all tutorial/rules/*.pl and tutorial/drivers/*_runner.pl files via prolog_xref,
# then execute every *_runner.pl driver.
$ErrorActionPreference = "Stop"

Write-Host "========================================================"
Write-Host "Step 1: prolog_xref check on all rules and drivers"
Write-Host "========================================================"

$allFiles = @(
    Get-ChildItem "tutorial/rules/*.pl" | Sort-Object Name
    Get-ChildItem "tutorial/drivers/*_runner.pl" | Sort-Object Name
)

foreach ($f in $allFiles) {
    $rel = $f.FullName.Replace("\", "/")
    $out = & swipl -q -g "use_module(library(prolog_xref)), xref_source('$rel', [silent(false)]), halt" 2>&1
    if ($LASTEXITCODE -ne 0 -or ($out | Out-String).Trim().Length -gt 0) {
        Write-Host "XREF ISSUE in $($f.Name):"
        Write-Host ($out | Out-String)
        throw "prolog_xref reported errors or warnings in $($f.Name)"
    }
    Write-Host "  [OK] $($f.Name)"
}

$drivers = Get-ChildItem "tutorial/drivers/*_runner.pl" | Sort-Object Name
foreach ($d in $drivers) {
    $rel = $d.FullName.Replace("\", "/")
    Write-Host ""
    Write-Host "========================================================"
    Write-Host "Running driver: $($d.Name)"
    Write-Host "========================================================"
    & swipl -q -l $rel -g run -t halt
    if ($LASTEXITCODE -ne 0) {
        throw "FAILED ($LASTEXITCODE): $($d.Name)"
    }
}

Write-Host ""
Write-Host "ALL 12 FILES PASSED prolog_xref AND ALL 6 DRIVERS PASSED."
