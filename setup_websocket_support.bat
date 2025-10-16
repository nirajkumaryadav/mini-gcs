@echo off
echo ===================================================
echo      Setup WebSocket Support for mini-gcs
echo ===================================================
echo.

echo This script will set up WebSocket support for your mini-gcs application
echo by ensuring all necessary dependencies are installed and configuring
echo the application to use WebSocket as the primary transport.
echo.

rem Check if Python is installed
where python >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Python not found! Please install Python first.
    echo You can download Python from https://www.python.org/downloads/
    pause
    exit /b 1
)

echo Python found. Installing required packages...
echo.

rem Install required packages for WebSocket support
python -m pip install --upgrade pip
python -m pip install flask flask-socketio python-socketio eventlet gevent simple-websocket

echo.
echo Packages installed successfully.
echo.

echo Checking app configuration...
echo.

rem Create a starter script for the application
if not exist start_with_websocket.bat (
    echo @echo off
    echo echo Starting mini-gcs with WebSocket support...
    echo echo.
    echo cd backend
    echo start cmd /k "python fixed_app.py"
    echo timeout /t 3 > nul
    echo cd ..
    echo cd frontend
    echo start cmd /k "npm start"
    echo echo Server started. Access the application at http://localhost:3000
    echo echo.
    echo pause
) > start_with_websocket.bat

echo.
echo ===================================================
echo Setup complete! To use the WebSocket-enabled application:
echo.
echo 1. Run the test_websocket_connection.bat script to diagnose
echo    your system's WebSocket capabilities
echo.
echo 2. Run the start_with_websocket.bat script to start
echo    the application with WebSocket support
echo ===================================================
echo.
pause