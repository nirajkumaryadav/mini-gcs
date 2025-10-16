@echo off
echo ===================================================
echo         WebSocket Connection Diagnostic Tool
echo ===================================================
echo.
echo This tool will help diagnose WebSocket connectivity issues
echo by testing your system's WebSocket capabilities.
echo.

rem Check if Python is installed
where python >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Python not found! Please install Python first.
    echo You can download Python from https://www.python.org/downloads/
    pause
    exit /b 1
)

echo Python found. Checking and installing required packages...
echo.

rem Install required packages
python -m pip install --upgrade pip
python -m pip install flask flask-socketio python-socketio eventlet gevent simple-websocket

echo.
echo Packages installed successfully.
echo.

echo Starting WebSocket diagnostic server...
cd /d "%~dp0backend"

echo.
echo ===================================================
echo  WebSocket Test Server starting in a new window...
echo  - A browser window will open automatically
echo  - Follow the instructions in the browser
echo  - The test results will help diagnose connectivity
echo ===================================================
echo.

start cmd /k "python websocket_test.py"

rem Wait briefly for the server to start
timeout /t 3 > nul

rem Open the test page in the browser
start http://localhost:5000

echo.
echo If a browser window doesn't open automatically,
echo please manually open: http://localhost:5000
echo.
echo When finished testing, close the server window.
echo ===================================================
pause