from flask import Flask
from flask_cors import CORS
from flask_socketio import SocketIO, emit
import time
import threading
import logging
import json
import random
import math

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['SECRET_KEY'] = 'zebu-mini-gcs-secret-key'

# Enable CORS with appropriate settings for WebSocket support
CORS(app, resources={r"/*": {"origins": "*"}}, supports_credentials=True)

# Initialize Socket.IO with proper WebSocket support
socketio = SocketIO(
    app, 
    cors_allowed_origins="*",
    async_mode='eventlet',  # Use eventlet for WebSocket support
    logger=True,  # Enable logging for debugging
    engineio_logger=True,  # Log engine.io events too
    ping_timeout=60,
    ping_interval=25,
    always_connect=True,
    manage_session=False,
    websocket=True  # Explicitly enable WebSocket transport
)

# Global variables for connection management
connection_status = "Disconnected"
telemetry_thread = None
stop_thread = False

# Simulated telemetry data generation
def generate_simulated_telemetry():
    """Generate simulated telemetry data for testing without SITL"""
    # Base coordinates (somewhere in the world)
    base_lat = 37.7749
    base_lon = -122.4194
    
    # Simulated flight path - slowly moving in a circle
    angle = time.time() % 360
    radius = 0.001  # Approximately 100m at most latitudes
    
    lat = base_lat + radius * math.sin(math.radians(angle))
    lon = base_lon + radius * math.cos(math.radians(angle))
    
    # Create simulated messages
    heartbeat = {
        'type': 'HEARTBEAT',
        'system_status': 4,  # MAV_STATE_ACTIVE
        'autopilot': 3,      # MAV_AUTOPILOT_ARDUPILOTMEGA
        'base_mode': 89,     # Armed + stabilize
        'custom_mode': 0
    }
    
    position = {
        'type': 'GLOBAL_POSITION_INT',
        'lat': lat,
        'lon': lon,
        'alt': 100 + 10 * math.sin(time.time() / 10),  # Altitude varying between 90-110m
        'relative_alt': 100 + 10 * math.sin(time.time() / 10),
        'vx': 2.0,
        'vy': 1.0,
        'vz': 0.1 * math.sin(time.time()),
        'hdg': (angle + 90) % 360  # Heading in direction of travel
    }
    
    vfr_hud = {
        'type': 'VFR_HUD',
        'airspeed': 10.5 + random.uniform(-0.5, 0.5),
        'groundspeed': 10.0 + random.uniform(-0.5, 0.5),
        'heading': (angle + 90) % 360,
        'throttle': 60 + 5 * math.sin(time.time() / 5),
        'alt': 100 + 10 * math.sin(time.time() / 10),
        'climb': 0.1 * math.sin(time.time() / 2)
    }
    
    attitude = {
        'type': 'ATTITUDE',
        'roll': 0.05 * math.sin(time.time()),
        'pitch': 0.03 * math.sin(time.time() / 1.5),
        'yaw': math.radians((angle + 90) % 360),
        'rollspeed': 0.01,
        'pitchspeed': 0.01,
        'yawspeed': 0.02
    }
    
    sys_status = {
        'type': 'SYS_STATUS',
        'voltage_battery': 12.5 - 0.01 * (time.time() % 100),  # Slowly decreasing battery voltage
        'current_battery': 15.0 + random.uniform(-1, 1),
        'battery_remaining': max(0, 100 - 0.05 * (time.time() % 2000))  # Slowly decreasing battery percentage
    }
    
    return [heartbeat, position, vfr_hud, attitude, sys_status]

# Telemetry processing thread
def telemetry_loop():
    """Process simulated telemetry in a separate thread and emit via WebSockets"""
    global connection_status, stop_thread
    
    home_position = None
    
    try:
        logger.info("Starting telemetry loop")
        connection_status = "Connected"
        socketio.emit('connection_status', {'status': connection_status})
        
        while not stop_thread:
            # Use simulated data
            telemetry_data = generate_simulated_telemetry()
            for data in telemetry_data:
                socketio.emit('telemetry', data)
                
                # Store home position from the first position message
                if data['type'] == 'GLOBAL_POSITION_INT' and home_position is None:
                    home_position = {
                        'lat': data['lat'],
                        'lon': data['lon'],
                        'alt': data['alt']
                    }
            
            # Sleep to simulate message rate
            time.sleep(1)
    
    except Exception as e:
        logger.error(f"Telemetry loop error: {e}")
        connection_status = "Disconnected"
        socketio.emit('connection_status', {'status': connection_status})
    
    finally:
        connection_status = "Disconnected"
        socketio.emit('connection_status', {'status': connection_status})
        logger.info("Telemetry loop stopped")

# Flask routes
@app.route('/')
def index():
    return "Mini GCS Backend Server"

# Socket.IO event handlers
@socketio.on('connect')
def handle_connect():
    logger.info("Client connected")
    emit('connection_status', {'status': connection_status})

@socketio.on('disconnect')
def handle_disconnect():
    logger.info("Client disconnected")

@socketio.on('connect_drone')
def handle_connect_drone():
    global telemetry_thread, stop_thread
    
    logger.info("Connection request received")
    
    # Stop existing telemetry thread if running
    if telemetry_thread and telemetry_thread.is_alive():
        stop_thread = True
        telemetry_thread.join()
    
    # Reset thread control flag
    stop_thread = False
    
    # Start new telemetry thread
    telemetry_thread = threading.Thread(target=telemetry_loop)
    telemetry_thread.daemon = True
    telemetry_thread.start()
    
    emit('connection_status', {'status': 'Connecting'})

@socketio.on('disconnect_drone')
def handle_disconnect_drone():
    global telemetry_thread, stop_thread, connection_status
    
    logger.info("Disconnection request received")
    
    # Stop telemetry thread
    if telemetry_thread and telemetry_thread.is_alive():
        stop_thread = True
        telemetry_thread.join()
    
    connection_status = "Disconnected"
    emit('connection_status', {'status': connection_status})

@socketio.on('command')
def handle_command(data):
    """Handle commands from the frontend"""
    command = data.get('command')
    params = data.get('params', {})
    
    logger.info(f"Command received: {command}, params: {params}")
    
    # Process different commands
    if command == 'takeoff':
        altitude = params.get('altitude', 10)
        # In a real implementation, send the actual MAVLink command to the drone
        # For simulation, just acknowledge
        emit('command_status', {
            'command': command,
            'status': 'success',
            'message': f"Takeoff command sent, target altitude: {altitude}m"
        })
    
    elif command == 'goto':
        lat = params.get('lat')
        lon = params.get('lon')
        alt = params.get('alt', 20)
        # In a real implementation, send the actual MAVLink command to the drone
        # For simulation, just acknowledge
        emit('command_status', {
            'command': command,
            'status': 'success',
            'message': f"Going to position: lat={lat}, lon={lon}, alt={alt}m"
        })
    
    elif command == 'rth':
        # Return to home command
        emit('command_status', {
            'command': command,
            'status': 'success',
            'message': "Return to home command sent"
        })
    
    else:
        emit('command_status', {
            'command': command,
            'status': 'error',
            'message': f"Unknown command: {command}"
        })

if __name__ == '__main__':
    logger.info("Starting Mini GCS Backend Server")
    
    # Import eventlet and monkey patch
    try:
        import eventlet
        eventlet.monkey_patch()
        logger.info("Using eventlet for WebSocket support")
    except ImportError:
        logger.warning("Eventlet not found, falling back to threading mode")
        # If eventlet isn't available, try other options
        try:
            import gevent
            import gevent.monkey
            gevent.monkey.patch_all()
            logger.info("Using gevent for WebSocket support")
        except ImportError:
            logger.warning("Neither eventlet nor gevent are available. WebSocket performance may be limited")
    
    # Run the server
    socketio.run(
        app, 
        host='0.0.0.0', 
        port=5000, 
        debug=True, 
        allow_unsafe_werkzeug=True,
        log_output=True
    )