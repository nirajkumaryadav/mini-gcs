@echo off
echo Starting Mini GCS with Polling Mode...

echo Installing backend dependencies...
cd %~dp0backend
python -m pip install flask flask-socketio flask-cors simple-websocket

echo Starting backend server (polling mode)...
start cmd /k "cd %~dp0backend && python polling_app.py"

echo Starting frontend server...
cd %~dp0frontend
start cmd /k "cd %~dp0frontend && npm start"

echo Setup complete! The Mini GCS should be accessible at http://localhost:3001