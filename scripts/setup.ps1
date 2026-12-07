# First-time setup on Windows (PowerShell).
# Checks the tools, creates the API's virtual environment, installs everything,
# creates the local database and loads the catalog. Safe to run again.
#
#   powershell -ExecutionPolicy Bypass -File scripts\setup.ps1
#   (or in VS Code: Terminal > Run Task > "Setup (first time)")

$root = Split-Path -Parent $PSScriptRoot
$log = Join-Path $root "setup.log"   # gitignored; the whole run is saved here for troubleshooting
Set-Content -Path $log -Value ("FILTHY CASUAL setup, {0}" -f (Get-Date -Format s))

function Log([string]$Text, [string]$Color = "Gray") {
    Write-Host $Text -ForegroundColor $Color
    Add-Content -Path $log -Value $Text
}

function Fail([string]$Message) {
    Log "`n$Message" "Red"
    Log "The full output is in setup.log" "Red"
    exit 1
}

# Runs one step, shows and logs everything it prints, and stops the setup if it fails.
function Step([string]$Title, [scriptblock]$Block) {
    Log "`n== $Title" "Yellow"
    $global:LASTEXITCODE = 0
    & $Block 2>&1 | ForEach-Object { $line = "$_"; Add-Content -Path $log -Value $line; $line } | Out-Host
    if ($LASTEXITCODE -ne 0) { Fail "Failed: $Title (exit code $LASTEXITCODE)" }
}

# 1. Tools
Log "== Checking tools" "Yellow"
if (-not (Get-Command git -ErrorAction SilentlyContinue)) { Fail "Git is missing. Install it: winget install Git.Git" }
if (-not (Get-Command node -ErrorAction SilentlyContinue)) { Fail "Node.js is missing. Install it: winget install OpenJS.NodeJS.LTS" }
$nodeVersion = [version]((node -v).TrimStart("v"))
if ($nodeVersion -lt [version]"20.19.0") { Fail "Node $nodeVersion is too old (Vite needs 20.19+). Update it: winget upgrade OpenJS.NodeJS.LTS" }

if (Get-Command py -ErrorAction SilentlyContinue) { $pyExe = "py"; $pyArgs = @("-3") }
elseif (Get-Command python -ErrorAction SilentlyContinue) { $pyExe = "python"; $pyArgs = @() }
else { Fail "Python is missing. Install it: winget install Python.Python.3.13" }
& $pyExe @pyArgs -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" 2>$null
if ($LASTEXITCODE -ne 0) { Fail "Python 3.10+ is needed. Install it: winget install Python.Python.3.13 (then reopen VS Code)" }
$pyPath = (Get-Command $pyExe).Source
$pyVersion = (& $pyExe @pyArgs --version 2>&1) -join " "
Log ("git OK, node {0}, {1} ({2})" -f $nodeVersion, $pyVersion, $pyPath)

# 2. API
Set-Location (Join-Path $root "api")
$venvPython = Join-Path (Get-Location) ".venv\Scripts\python.exe"
if (-not (Test-Path $venvPython)) {
    Step "Creating the API virtual environment (api\.venv)" { & $pyExe @pyArgs -m venv .venv }
}
Step "Installing API packages" { & $venvPython -m pip install --disable-pip-version-check --progress-bar off -r requirements.txt }
if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Log "Created api\.env from .env.example (demo checkout on, no Stripe keys yet)"
}
Step "Creating the local database" { & $venvPython manage.py migrate }
Step "Loading the catalog" { & $venvPython manage.py seed_catalog }

# 3. Storefront
Set-Location (Join-Path $root "web")
Step "Installing storefront packages" { npm ci --no-audit --no-fund }

Set-Location $root
Log "`nDone. Start the store: Ctrl+Shift+B (the 'Start store' task)." "Green"
Log "Storefront: http://localhost:5173   API: http://127.0.0.1:8000/api/health"
Log "Admin: run 'api\.venv\Scripts\python.exe api\manage.py createsuperuser' once, then open http://127.0.0.1:8000/admin"
