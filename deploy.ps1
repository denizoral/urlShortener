# deploy.ps1
# This script automates the deployment and startup of the URL shortener application.
# It will:
# 1. Set up and run the Python backend.
# 2. Set up and run the React frontend.
#
# To run this script:
# 1. Open PowerShell as an Administrator.
# 2. Navigate to the project root directory.
# 3. Run 'Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process' to allow script execution.
# 4. Run './deploy.ps1'.

# Function to check if a command exists
function Command-Exists {
    param([string]$command)
    $exists = Get-Command $command -ErrorAction SilentlyContinue
    return $null -ne $exists
}

Write-Host "Starting URL Shortener Application Deployment..." -ForegroundColor Green

# --- Backend Setup ---
Write-Host "Setting up Python backend..." -ForegroundColor Cyan
Push-Location backend

# Check for virtual environment
if (-not (Test-Path "venv")) {
    Write-Host "Creating Python virtual environment..."
    python -m venv venv
}

# Activate virtual environment and install dependencies
Write-Host "Installing Python requirements..."
# The following command activates the venv for the current scope
. .\venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Start Flask backend in a new window (background process)
Write-Host "Starting Flask backend server on http://0.0.0.0:5000" -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", ". .\venv\Scripts\Activate.ps1; python app.py"

Pop-Location

# --- Frontend Setup ---
Write-Host "Setting up Node.js frontend..." -ForegroundColor Cyan
Push-Location frontend

# Install npm dependencies
Write-Host "Installing npm packages..."
npm install

# Build the React app for production
Write-Host "Building React application for production..."
npm run build

# Check if 'serve' is installed, if not, install it globally
if (-not (npm list -g serve | Select-String "serve")) {
    Write-Host "'serve' is not installed. Installing it globally..." -ForegroundColor Yellow
    npm install -g serve
}

# Start frontend server for the production build in a new window
Write-Host "Starting frontend production server on http://0.0.0.0:3000" -ForegroundColor Yellow
# The '-l' flag for 'serve' listens on a specific URL. We use 0.0.0.0 to make it accessible.
Start-Process powershell -ArgumentList "-NoExit", "-Command", "serve -s build -l 3000"

Pop-Location

Write-Host "Deployment complete!" -ForegroundColor Green
Write-Host "Backend should be accessible at http://<your-server-ip>:5000"
Write-Host "Frontend should be accessible at http://<your-server-ip>:3000"
