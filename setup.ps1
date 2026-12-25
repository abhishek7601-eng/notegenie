# Run: powershell -ExecutionPolicy Bypass -File .\setup.ps1
Set-Location $PSScriptRoot
$ver = $null
if (Get-Command py -ErrorAction SilentlyContinue) {
    foreach ($v in "3.12", "3.11", "3.13") {
        py "-$v" --version *> $null
        if ($LASTEXITCODE -eq 0) { $ver = $v; break }
    }
}
if (-not $ver) {
    Write-Host "Python 3.12 not found. Run: winget install Python.Python.3.12  (then reopen VS Code)" -ForegroundColor Red
    exit 1
}
if (-not (Test-Path .venv)) { py "-$ver" -m venv .venv }
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { Write-Host "Install failed. See the error above." -ForegroundColor Red; exit 1 }
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
Write-Host "Setup done. Put your API key in .env, then run run.ps1" -ForegroundColor Green
