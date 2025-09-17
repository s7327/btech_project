@echo off
echo 🔧 Lab Report Visualization Setup & Test
echo =========================================
echo.

cd backend

echo [1/4] Installing Python dependencies...
pip install -r python_requirements.txt
if %errorlevel% neq 0 (
    echo ❌ Error installing Python dependencies!
    echo 💡 Make sure Python and pip are installed
    pause
    exit /b 1
)

echo.
echo [2/4] Installing Node.js dependencies...
npm install
if %errorlevel% neq 0 (
    echo ❌ Error installing Node.js dependencies!
    pause
    exit /b 1
)

echo.
echo [3/4] Testing lab visualization with sample data...
python test_lab_visualization.py
if %errorlevel% neq 0 (
    echo ⚠️ Test had issues, but continuing...
)

echo.
echo [4/4] Instructions for testing with your lab report:
echo.
echo ✅ Setup completed!
echo.
echo 📋 To test the integration:
echo   1. Start Python service: python lab_visualization_service.py
echo   2. Start Node backend: npm run server
echo   3. Upload AYAN JAIN's PDF through your frontend
echo.
echo 🔍 If visualization doesn't work:
echo   - Check Python service logs in the terminal
echo   - Verify both services are running on different ports
echo   - Check if test_ayan_chart.png was created
echo.
pause