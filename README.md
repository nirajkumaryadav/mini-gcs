# Mini Ground Control Station

A cross-platform desktop application that simulates real-time drone telemetry visualization, map-based tracking, and connection management with robust WebSocket support.

> **GitHub Repository**: [https://github.com/nirajkumaryadav/mini-gcs](https://github.com/nirajkumaryadav/mini-gcs)

## Overview

This project implements a Ground Control Station (GCS) for monitoring and controlling drones. It features:

- Real-time drone telemetry visualization
- Map-based tracking using Mapbox
- Connection management through WebSockets
- Drone control capabilities (takeoff, go-to, RTH)
- Clean, modular architecture

## Architecture

The application consists of two main components:

1. **Backend (Flask)**

   - WebSocket server using Flask-SocketIO
   - MAVLink message handling for drone telemetry
   - Drone control interface

2. **Frontend (React)**
   - Real-time telemetry display
   - Map visualization with Mapbox
   - Control panel for drone operations
   - Connection status monitoring

## Prerequisites

### SITL Setup

For complete functionality, you need to set up a drone simulation environment:

1. Follow the [ArduPilot SITL setup guide](https://ardupilot.org/dev/docs/sitl-simulator-software-in-the-loop.html) for your operating system.
2. Launch a drone instance which can be accessed via MAVLink.

### Mapbox Account

The map visualization uses Mapbox:

1. Create a free [Mapbox account](https://account.mapbox.com/auth/signup/)
2. Get your access token
3. Replace `YOUR_MAPBOX_ACCESS_TOKEN` in `frontend/src/components/MapView.js` with your token

## Installation

### Quick Setup (Windows)

Run the included startup script:

```
start_app.bat
```

This will install all dependencies and start both the backend and frontend servers.

### Manual Setup

#### Backend

```bash
cd backend
pip install -r requirements.txt
# If you encounter dependency errors, try:
pip install flask flask-socketio flask-cors python-socketio eventlet simple-websocket

# Run the fixed backend with proper CORS support:
python fixed_app.py
```

#### Frontend

```bash
cd frontend
npm install
npm start
```

### Docker Setup

The application can be containerized using Docker:

```bash
docker-compose up -d
```

## Usage

1. Open the application in your browser at `http://localhost:3000` (development) or `http://localhost` (Docker)
2. Click "Connect" to establish connection with the drone/simulator
3. View real-time telemetry data on the right panel
4. Use the map to track drone position
5. Use the Control Panel to send commands to the drone:
   - Takeoff to a specified altitude
   - Go to a specific GPS position
   - Return to home
   - Create and execute waypoint missions

## Supported MAVLink Messages

- **HEARTBEAT**: Connection status of the drone
- **GLOBAL_POSITION_INT**: GPS coordinates and altitude
- **VFR_HUD**: Airspeed, groundspeed, heading, throttle, and altitude
- **ATTITUDE**: Roll, pitch, and yaw information
- **SYS_STATUS**: Battery information

## Development

### Project Structure

```
mini-gcs/
├── backend/
│   ├── app.py                     # Standard Flask application
│   ├── fixed_app.py               # WebSocket-optimized Flask app
│   ├── websocket_test.py          # WebSocket testing tool
│   ├── requirements.txt           # Python dependencies
│   └── Dockerfile                 # Backend Docker config
├── frontend/
│   ├── public/                    # Static assets
│   ├── src/
│   │   ├── components/            # React components
│   │   │   ├── ConnectionStatus.js
│   │   │   ├── ControlPanel.js
│   │   │   ├── MapView.js
│   │   │   └── TelemetryPanel.js
│   │   ├── App.js                 # Main React component
│   │   └── index.js               # React entry point
│   ├── package.json               # Frontend dependencies
│   └── Dockerfile                 # Frontend Docker config
├── .gitignore                     # Git ignore configuration
├── LICENSE                        # MIT License
├── README.md                      # Project documentation
├── WEBSOCKET_GUIDE.md             # WebSocket troubleshooting
├── cleanup.bat                    # Script to remove temp files
├── docker-compose.yml             # Docker configuration
├── start_app.bat                  # Main startup script
├── start_with_websocket.bat       # WebSocket-enabled startup
├── test_websocket_connection.bat  # WebSocket connection tester
└── setup_websocket_support.bat    # WebSocket setup script
```

## Troubleshooting

### WebSocket Connection Issues

If you encounter CORS or WebSocket connection errors:

1. Make sure both frontend and backend are running
2. Check that the backend is using `fixed_app.py` and not `app.py`
3. Ensure you have installed all required dependencies:
   ```bash
   pip install flask flask-socketio flask-cors python-socketio eventlet simple-websocket
   ```
4. Make sure your browser is connecting to `http://localhost:3000`
5. If the issue persists, try clearing your browser cache or using a different browser

### Other Common Issues

- **Map Not Loading**: Verify your Mapbox access token is correctly set
- **Missing Logo Errors**: The error for missing logo192.png is expected and doesn't affect functionality
- **Port Conflicts**: If you see errors about ports already in use, check if any other applications are using ports 3000 or 5000

## Setting Up a Python Virtual Environment

For better dependency management, it's recommended to use a virtual environment:

### Windows

```powershell
# Create virtual environment
python -m venv .venv

# Activate it
.\.venv\Scripts\Activate.ps1

# Install dependencies
cd backend
python -m pip install -r requirements.txt
```

### macOS/Linux

```bash
# Create virtual environment
python -m venv .venv

# Activate it
source .venv/bin/activate

# Install dependencies
cd backend
python -m pip install -r requirements.txt
```

## GitHub Repository

This project is hosted at: [https://github.com/nirajkumaryadav/mini-gcs](https://github.com/nirajkumaryadav/mini-gcs)

### Prerequisites

1. [Install Git](https://git-scm.com/downloads) on your computer if you haven't already
2. Configure Git with your credentials:
   ```
   git config --global user.name "Your Name"
   git config --global user.email "your.email@example.com"
   ```

### Uploading to the Repository

#### Option 1: Using the Helper Script (Recommended)

Simply run the included helper script:

```bash
upload_to_github.bat
```

This interactive script will:

1. Clean up unnecessary files
2. Initialize Git if needed
3. Configure Git user information (optional)
4. Commit your changes with a custom message
5. Set up the remote repository
6. Push your code to GitHub

#### Option 2: Manual Commands

If you prefer to use Git commands directly:

```bash
# Navigate to the project directory
cd C:\Users\Victus\Desktop\zebu\mini-gcs

# Initialize git repository
git init

# Add all files
git add .

# Commit
git commit -m "Update with WebSocket support"

# Add the remote repository
git remote add origin https://github.com/nirajkumaryadav/mini-gcs.git

# Push to GitHub (use -f only if you want to overwrite existing history)
git push -u origin master
```

### Updating Your Repository

After making changes:

```bash
# Stage changes
git add .

# Commit
git commit -m "Description of changes"

# Push
git push
```
