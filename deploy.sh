#!/bin/bash

# deploy.sh
# This script automates the deployment and startup of the URL shortener application on a Linux server.
# It will:
# 1. Set up and run the Python backend using Gunicorn.
# 2. Set up and run the React frontend using serve.
#
# To run this script:
# 1. Make sure you have python3, pip, and npm installed on your server.
# 2. Place this script in the root of your project.
# 3. Make the script executable: chmod +x deploy.sh
# 4. Run the script: ./deploy.sh

echo "Starting URL Shortener Application Deployment for Linux..."

# --- Prerequisite Check ---
command -v python3 >/dev/null 2>&1 || { echo >&2 "python3 is required but it's not installed. Aborting."; exit 1; }
command -v npm >/dev/null 2>&1 || { echo >&2 "npm is required but it's not installed. Aborting."; exit 1; }

# --- Backend Setup ---
echo "--- Setting up Python backend... ---"
cd backend || { echo "Backend directory not found!"; exit 1; }

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment and install dependencies
echo "Activating virtual environment and installing Python requirements..."
source venv/bin/activate
pip install -r requirements.txt

# Start Flask backend with Gunicorn as a background process
echo "Starting Gunicorn server for backend on http://0.0.0.0:5000..."
# The 'nohup' command runs the process in the background and '&' detaches it from the terminal.
# Output is redirected to gunicorn.log.
nohup gunicorn --workers 4 --bind 0.0.0.0:5000 app:app > ../gunicorn.log 2>&1 &
echo "Backend started. PID: $!"

# Deactivate virtual environment
deactivate
cd ..

# --- Frontend Setup ---
echo "--- Setting up Node.js frontend... ---"
cd frontend || { echo "Frontend directory not found!"; exit 1; }

# Install npm dependencies
echo "Installing npm packages..."
npm install

# Build the React app for production
echo "Building React application for production..."
npm run build

# Start frontend server for the production build as a background process
echo "Starting production server for frontend on http://0.0.0.0:3000..."
# We use npx to ensure 'serve' is available.
# The 'nohup' command runs the process in the background. Output is redirected to serve.log.
nohup npx serve -s build -l 3000 > ../serve.log 2>&1 &
echo "Frontend started. PID: $!"

cd ..

echo "--- Deployment complete! ---"
echo "Backend should be accessible at http://<your-server-ip>:5000"
echo "Frontend should be accessible at http://<your-server-ip>:3000"
echo "Backend logs are in gunicorn.log"
echo "Frontend logs are in serve.log"
