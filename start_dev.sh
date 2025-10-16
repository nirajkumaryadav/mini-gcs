#!/bin/bash

echo "Starting Mini GCS Development Environment..."

# Start backend server
gnome-terminal -- bash -c "cd backend && python -m pip install -r requirements.txt && python app.py; bash"

# Wait a moment for backend to initialize
sleep 5

# Start frontend development server
gnome-terminal -- bash -c "cd frontend && npm install && npm start; bash"

echo "Mini GCS servers starting. You can access the application at http://localhost:3000"