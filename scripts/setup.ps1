# First-time setup on Windows (PowerShell).
# Checks the tools, creates the API's virtual environment, installs everything,
# creates the local database and loads the catalog. Safe to run again.
#
#   powershell -ExecutionPolicy Bypass -File scripts\setup.ps1
#   (or in VS Code: Terminal > Run Task > "Setup (first time)")

$root = Split-Path -Parent $PSScriptRoot

function Fail([string]$Message) {
    Write-Host "`n$Message" -ForegroundColor Red
    exit 1
}

function Step([string]$Title, [scriptblock]$Block) {
    Write-Host "`n== $Title" -ForegroundColor Yellow
    $global:LASTEXITCODE = 0
    & $Block
    if ($LASTEXITCODE -ne 0) { Fail "Failed: $Title" }
}

# 1. Tools
Write-Host "== Checking tools" -ForegroundColor Yellow
if (-not (Get-Command git -ErrorAction SilentlyContinue)) { Fail "Git is missing. Install it: winget install Git.Git" }
if (-not (Get-Command node -ErrorAction SilentlyContinue)) { Fail "Node.js is missing. Install it: winget install OpenJS.NodeJS.LTS" }
$nodeVersion = [version]((node -v).TrimStart("v"))
if ($nodeVersion -lt [version]"20.19.0") { Fail "Node $nodeVersion is too old (Vite needs 20.19+). Update it: winget upgrade OpenJS.NodeJS.LTS" }

if (Get-Command py -ErrorAction SilentlyContinue) { $pyExe = "py"; $pyArgs = @("-3") }
elseif (Get-Command python -ErrorAction SilentlyContinue) { $pyExe = "python"; $pyArgs = @() }
else { Fail "Python is missing. Install it: winget install Python.Python.3.13" }
& $pyExe @pyArgs -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" 2>$null
if ($LASTEXITCODE -ne 0) { Fail "Python 3.10+ is needed. Install it: winget install Python.Python.3.13 (then reopen VS Code)" }
Write-Host ("git, node {0}, python OK" -f $nodeVersion)

# 2. API
Set-Location (Join-Path $root "api")
$venvPython = Join-Path (Get-Location) ".venv\Scripts\python.exe"
if (-not (Test-Path $venvPython)) {
    Step "Creating the API virtual environment (api\.venv)" { & $pyExe @pyArgs -m venv .venv }
}
Step "Installing API packages" { & $venvPython -m pip install --disable-pip-version-check -q -r requirements.txt }
if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host "Created api\.env from .env.example (demo checkout on, no Stripe keys yet)"
}
Step "Creating the local database" { & $venvPython manage.py migrate }
Step "Loading the catalog" { & $venvPython manage.py seed_catalog }

# 3. Storefront
Set-Location (Join-Path $root "web")
Step "Installing storefront packages" { npm ci --no-audit --no-fund }

Set-Location $root
Write-Host "`nDone. Start the store: Terminal > Run Build Task (Ctrl+Shift+B), or run the 'Start store' task." -ForegroundColor Green
Write-Host "Storefront: http://localhost:5173   API: http://127.0.0.1:8000/api/health"
Write-Host "Admin: run 'api\.venv\Scripts\python.exe api\manage.py createsuperuser' once, then open http://127.0.0.1:8000/admin"
