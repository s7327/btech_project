@echo off
echo Starting Lab Report Analysis Pipeline...
echo.

echo [1/4] Installing Python dependencies...
cd backend
pip install -r python_requirements.txt
if %errorlevel% neq 0 (
    echo Error installing Python dependencies!
    pause
    exit /b 1
)

echo.
echo [2/4] Installing Node.js dependencies...
npm install
if %errorlevel% neq 0 (
    echo Error installing Node.js dependencies!
    pause
    exit /b 1
)

echo.
echo [3/4] Starting Python Lab Visualization Service on port 5001...
start "Lab Visualization Service" cmd /k "python lab_visualization_service.py"

echo.
echo [4/4] Starting Node.js Backend on port 4000...
timeout /t 3 /nobreak > nul
start "Node.js Backend" cmd /k "npm run server"

echo.
echo ✅ Services started successfully!
echo.
echo 📊 Lab Visualization Service: http://localhost:5001
echo 🚀 Main Backend API: http://localhost:4000
echo.
echo Press any key to exit...
pause > nul