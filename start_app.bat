@echo off
echo Starting Mini GCS Setup...

echo Installing backend dependencies...
cd %~dp0backend
python -m pip install -r requirements.txt

echo Starting backend server...
start cmd /k "cd %~dp0backend && python fixed_app.py"

echo Installing frontend dependencies...
cd %~dp0frontend
call npm install

echo Starting frontend server...
start cmd /k "cd %~dp0frontend && npm start"

echo Setup complete! The Mini GCS should be accessible at http://localhost:3000