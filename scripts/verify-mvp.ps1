$ErrorActionPreference = 'Stop'
$repo = Split-Path $PSScriptRoot -Parent
$target = Join-Path $env:TEMP ("ferry-mvp-" + [guid]::NewGuid())
$remote = git -C $repo remote get-url origin
if ($LASTEXITCODE) { throw "Cannot read origin" }
$expected = git -C $repo rev-parse HEAD
if ($LASTEXITCODE) { throw "Cannot read local commit" }
git clone --branch main --single-branch $remote $target
if ($LASTEXITCODE) { throw "Clone failed" }
Push-Location $target
try {
    $actual = git rev-parse HEAD
    if ($actual -ne $expected) { throw "Remote main differs from local HEAD" }
    python -m venv .venv
    if ($LASTEXITCODE) { throw "Environment creation failed" }
    $py = '.\.venv\Scripts\python.exe'
    & $py -m pip install -r requirements-refine.txt
    if ($LASTEXITCODE) { throw "Installation failed" }
    & $py -m src.designer
    if ($LASTEXITCODE) { throw "Default run failed" }
    & $py -m unittest discover -s tests
    if ($LASTEXITCODE) { throw "Tests failed" }
    $changes = git status --porcelain
    if ($LASTEXITCODE -or $changes) { throw "Check fresh clone status" }
    Write-Host "Verified MVP commit $actual in $target"
} finally {
    Pop-Location
}
