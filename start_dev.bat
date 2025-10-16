@echo off
echo Starting Mini GCS Development Environment...

REM Start backend server
start cmd /k "cd backend && python -m pip install -r requirements.txt && python -m pip install flask-cors && python fixed_app.py"

REM Wait a moment for backend to initialize
timeout /t 5

REM Start frontend development server
start cmd /k "cd frontend && npm install && npm start"

echo Mini GCS servers starting. You can access the application at http://localhost:3000