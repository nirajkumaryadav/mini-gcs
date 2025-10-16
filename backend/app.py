from flask import Flask, render_template
from flask_socketio import SocketIO, emit
import time
import threading
import logging
import json
import random
import math

# For pymavlink - only import if available
try:
    from pymavlink import mavutil
except ImportError:
    print("Warning: pymavlink not installed, using simulation mode only")

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['SECRET_KEY'] = 'zebu-mini-gcs-secret-key'
socketio = SocketIO(app, cors_allowed_origins="*")

# Global variables for connection management
drone_connection = None
connection_status = "Disconnected"
telemetry_thread = None
stop_thread = False

# MAVLink message handling
def parse_mavlink_message(msg):
    """Parse different types of MAVLink messages and extract relevant telemetry data"""
    data = {}
    
    if msg.get_type() == 'HEARTBEAT':
        data = {
            'type': 'HEARTBEAT',
            'system_status': msg.system_status,
            'autopilot': msg.autopilot,
            'base_mode': msg.base_mode,
            'custom_mode': msg.custom_mode
        }
    
    elif msg.get_type() == 'GLOBAL_POSITION_INT':
        data = {
            'type': 'GLOBAL_POSITION_INT',
            'lat': msg.lat / 1e7,  # Convert to degrees
            'lon': msg.lon / 1e7,  # Convert to degrees
            'alt': msg.alt / 1000,  # Convert to meters
            'relative_alt': msg.relative_alt / 1000,  # Convert to meters
            'vx': msg.vx / 100,  # Convert to m/s
            'vy': msg.vy / 100,  # Convert to m/s
            'vz': msg.vz / 100,  # Convert to m/s
            'hdg': msg.hdg / 100  # Convert to degrees
        }
    
    elif msg.get_type() == 'VFR_HUD':
        data = {
            'type': 'VFR_HUD',
            'airspeed': msg.airspeed,
            'groundspeed': msg.groundspeed,
            'heading': msg.heading,
            'throttle': msg.throttle,
            'alt': msg.alt,
            'climb': msg.climb
        }
    
    elif msg.get_type() == 'ATTITUDE':
        data = {
            'type': 'ATTITUDE',
            'roll': msg.roll,
            'pitch': msg.pitch,
            'yaw': msg.yaw,
            'rollspeed': msg.rollspeed,
            'pitchspeed': msg.pitchspeed,
            'yawspeed': msg.yawspeed
        }
    
    elif msg.get_type() == 'SYS_STATUS':
        data = {
            'type': 'SYS_STATUS',
            'voltage_battery': msg.voltage_battery / 1000.0,  # Convert to volts
            'current_battery': msg.current_battery / 100.0,   # Convert to amps
            'battery_remaining': msg.battery_remaining        # Percentage
        }
    
    return data

# Telemetry generation (used for simulation when SITL is not available)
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
    """Process MAVLink messages in a separate thread and emit them via WebSockets"""
    global drone_connection, connection_status, stop_thread
    
    use_simulation = True  # Set to False to use actual SITL connection
    home_position = None
    
    try:
        if not use_simulation:
            # Try to connect to SITL
            try:
                # Connection string format: 'udpin:localhost:14550'
                # This is the default SITL connection
                connection_string = 'udpin:localhost:14550'
                logger.info(f"Connecting to drone at {connection_string}")
                drone_connection = mavutil.mavlink_connection(connection_string)
                
                # Wait for heartbeat to establish connection
                logger.info("Waiting for heartbeat...")
                drone_connection.wait_heartbeat()
                logger.info("Heartbeat received!")
                connection_status = "Connected"
                socketio.emit('connection_status', {'status': connection_status})
            except Exception as e:
                logger.error(f"Failed to connect to SITL: {e}")
                use_simulation = True
        
        logger.info("Starting telemetry loop")
        
        while not stop_thread:
            if use_simulation:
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
            else:
                # Use actual MAVLink messages
                msg = drone_connection.recv_match(blocking=True, timeout=1.0)
                if msg:
                    if msg.get_type() != 'BAD_DATA':
                        data = parse_mavlink_message(msg)
                        if data:
                            socketio.emit('telemetry', data)
                            
                            # Store home position from the first position message
                            if data['type'] == 'GLOBAL_POSITION_INT' and home_position is None:
                                home_position = {
                                    'lat': data['lat'],
                                    'lon': data['lon'],
                                    'alt': data['alt']
                                }
    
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
    import math  # Import here to avoid circular import
    
    logger.info("Starting Mini GCS Backend Server")
    app.run(debug=True, host='0.0.0.0', port=5000)