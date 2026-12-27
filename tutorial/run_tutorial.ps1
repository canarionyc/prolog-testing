# Run all 6 progressive s(CASP) tutorial lessons and verify exit codes.
$ErrorActionPreference = "Stop"

function Invoke-Step {
    param(
        [string]$Title,
        [string[]]$CmdArgs
    )
    Write-Host ""
    Write-Host "========================================================"
    Write-Host $Title
    Write-Host "========================================================"
    & swipl @CmdArgs
    if ($LASTEXITCODE -ne 0) {
        throw "FAILED ($LASTEXITCODE): $Title"
    }
}

Invoke-Step "Lesson 01a: flies(X) -- tweety and hero" @(
    "sscasp", "-s", "0", "--tree", "--human", "tutorial/01_birds_defaults.pl"
)
Invoke-Step "Lesson 01b: -flies(X) -- sam, john, and others" @(
    "sscasp", "-s", "0", "--tree", "--human", "--no-nmr", "--query=-flies(X)", "tutorial/01_birds_defaults.pl"
)
Invoke-Step "Lesson 02: opera(D) -- competing worlds and hard ban" @(
    "sscasp", "-s", "0", "--tree", "--human", "tutorial/02_opera_worlds.pl"
)
Invoke-Step "Lesson 03a: subsanacion for case_urban (2 paths)" @(
    "sscasp", "-s", "0", "--tree", "--human", "tutorial/03_abduction_subsanacion.pl"
)
Invoke-Step "Lesson 03b: subsanacion for case_enp (restitution only)" @(
    "sscasp", "-s", "0", "--tree", "--human", "--query=legality_restored(case_enp, Path)", "tutorial/03_abduction_subsanacion.pl"
)
Invoke-Step "Lesson 04: symbolic CLP(Q) permit tiers for tower_b" @(
    "sscasp", "-s", "0", "--tree", "--no-nmr", "tutorial/04_permit_clpq.pl"
)
Invoke-Step "Lesson 05a: symbolic prescription for lot_clean (Tnow > 2024)" @(
    "sscasp", "-s", "0", "--tree", "--no-nmr", "--human", "tutorial/05_deadlines_event_calculus.pl"
)
Invoke-Step "Lesson 05b: -prescribed(lot_enp, 2026)" @(
    "sscasp", "-s", "0", "--tree", "--no-nmr", "--human", "--query=-prescribed(lot_enp, 2026)", "tutorial/05_deadlines_event_calculus.pl"
)
Invoke-Step "Lesson 05c: -prescribed(lot_inspected, 2026)" @(
    "sscasp", "-s", "0", "--tree", "--no-nmr", "--human", "--query=-prescribed(lot_inspected, 2026)", "tutorial/05_deadlines_event_calculus.pl"
)
Invoke-Step "Lesson 06: embedded library(scasp) modular rules and cases" @(
    "-Dsscasp", "-q", "-l", "tutorial/06_modular_rules_and_cases.pl", "-g", "demo", "-t", "halt"
)

Write-Host ""
Write-Host "ALL 6 TUTORIAL LESSONS PASSED."
