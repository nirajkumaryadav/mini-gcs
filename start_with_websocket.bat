@echo off
echo Starting Mini GCS with WebSocket Support...

echo Installing backend dependencies...
cd %~dp0backend
python -m pip install flask flask-socketio flask-cors eventlet gevent gevent-websocket simple-websocket

echo Starting backend server with WebSocket support...
start cmd /k "cd %~dp0backend && python fixed_app.py"

echo Starting frontend server...
cd %~dp0frontend
start cmd /k "cd %~dp0frontend && npm start"

echo Setup complete! The Mini GCS should be accessible at http://localhost:3000 or http://localhost:3001
echo WebSocket support is enabled for better real-time communication.