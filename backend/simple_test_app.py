from flask import Flask
from flask_cors import CORS
from flask_socketio import SocketIO, emit
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['SECRET_KEY'] = 'zebu-mini-gcs-secret-key'

# Enable CORS
CORS(app, resources={r"/*": {"origins": "*"}})

# Initialize Socket.IO with only polling for reliability
socketio = SocketIO(
    app, 
    cors_allowed_origins="*", 
    async_mode='threading',
    logger=True,
    engineio_logger=True,
    ping_timeout=60,
    ping_interval=25,
    allow_upgrades=False  # Disable transport upgrades to WebSocket
)

@app.route('/')
def index():
    return "Mini GCS Test Backend Server"

@socketio.on('connect')
def handle_connect():
    logger.info("Client connected")
    emit('server_message', {'message': 'Connected to server'})

@socketio.on('disconnect')
def handle_disconnect():
    logger.info("Client disconnected")

@socketio.on('test_message')
def handle_test_message(data):
    logger.info(f"Received test message: {data}")
    emit('server_response', {'response': f'Server received: {data}'})

if __name__ == '__main__':
    logger.info("Starting Mini GCS Test Backend Server")
    socketio.run(app, host='0.0.0.0', port=5000, debug=True, allow_unsafe_werkzeug=True)