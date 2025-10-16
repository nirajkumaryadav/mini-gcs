@echo off
echo Running WebSocket Connection Test...

cd %~dp0backend
echo Installing required packages...
python -m pip install flask flask-socketio eventlet gevent simple-websocket

echo Starting WebSocket test server...
start cmd /k "cd %~dp0backend && python websocket_test.py"

echo Opening WebSocket test page in browser...
timeout /t 2 > nul
start "" http://localhost:5000

echo Test server running. Open the browser to test WebSocket connection.
echo Close the terminal window to stop the test server.