@echo off
echo Installing WebSocket dependencies...

cd %~dp0backend
echo Installing Flask and Socket.IO packages...
python -m pip install flask flask-socketio flask-cors python-engineio python-socketio

echo Installing WebSocket support packages...
python -m pip install eventlet gevent gevent-websocket simple-websocket

echo Done!
echo.
echo Now you can run the application with WebSocket support using:
echo   cd backend
echo   python fixed_app.py
echo.
echo Then in another terminal:
echo   cd frontend
echo   npm start
echo.
pause