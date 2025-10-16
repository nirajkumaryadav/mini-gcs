from flask import Flask, render_template_string
from flask_socketio import SocketIO
import logging
import sys

# Configure logging
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Print Python and package versions
logger.info(f"Python version: {sys.version}")

try:
    import flask_socketio
    logger.info(f"Flask-SocketIO version: {flask_socketio.__version__}")
except ImportError:
    logger.error("Flask-SocketIO not installed!")

try:
    import python_socketio
    logger.info(f"python-socketio version: {python_socketio.__version__}")
except ImportError:
    logger.error("python-socketio not installed!")

try:
    import eventlet
    logger.info(f"eventlet version: {eventlet.__version__}")
    HAS_EVENTLET = True
except ImportError:
    logger.warning("eventlet not installed!")
    HAS_EVENTLET = False

try:
    import gevent
    logger.info(f"gevent version: {gevent.__version__}")
    HAS_GEVENT = True
except ImportError:
    logger.warning("gevent not installed!")
    HAS_GEVENT = False

# Create Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = 'test-key'

# Initialize Socket.IO
if HAS_EVENTLET:
    logger.info("Using eventlet for Socket.IO")
    socketio = SocketIO(app, async_mode='eventlet', cors_allowed_origins="*", logger=True)
elif HAS_GEVENT:
    logger.info("Using gevent for Socket.IO")
    socketio = SocketIO(app, async_mode='gevent', cors_allowed_origins="*", logger=True)
else:
    logger.info("Using threading mode for Socket.IO")
    socketio = SocketIO(app, async_mode='threading', cors_allowed_origins="*", logger=True)

# HTML template with JavaScript
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>WebSocket Test</title>
    <script src="https://cdn.socket.io/4.4.1/socket.io.min.js"></script>
    <style>
        body { font-family: Arial, sans-serif; max-width: 800px; margin: 0 auto; padding: 20px; }
        #log { height: 300px; border: 1px solid #ccc; overflow-y: auto; padding: 10px; margin: 10px 0; }
        .success { color: green; }
        .error { color: red; }
        .info { color: blue; }
    </style>
</head>
<body>
    <h1>WebSocket Connection Test</h1>
    <p>This page tests the WebSocket connection to the server.</p>
    <div>
        <button id="connectBtn">Connect</button>
        <button id="disconnectBtn" disabled>Disconnect</button>
        <button id="sendBtn" disabled>Send Test Message</button>
    </div>
    <h2>Connection Log:</h2>
    <div id="log"></div>

    <script>
        const logDiv = document.getElementById('log');
        const connectBtn = document.getElementById('connectBtn');
        const disconnectBtn = document.getElementById('disconnectBtn');
        const sendBtn = document.getElementById('sendBtn');
        let socket = null;

        function log(message, type = 'info') {
            const entry = document.createElement('div');
            entry.className = type;
            entry.textContent = `${new Date().toLocaleTimeString()} - ${message}`;
            logDiv.appendChild(entry);
            logDiv.scrollTop = logDiv.scrollHeight;
        }

        connectBtn.addEventListener('click', () => {
            log('Attempting to connect...');
            
            // Create Socket.IO connection
            socket = io('http://localhost:5000', {
                reconnection: true,
                reconnectionAttempts: 3,
                transports: ['websocket', 'polling']
            });

            // Socket.IO event listeners
            socket.on('connect', () => {
                log(`Connected! Transport: ${socket.io.engine.transport.name}`, 'success');
                connectBtn.disabled = true;
                disconnectBtn.disabled = false;
                sendBtn.disabled = false;
                
                socket.io.engine.on('upgrade', () => {
                    log(`Transport upgraded to: ${socket.io.engine.transport.name}`, 'success');
                });
            });

            socket.on('disconnect', () => {
                log('Disconnected', 'error');
                connectBtn.disabled = false;
                disconnectBtn.disabled = true;
                sendBtn.disabled = true;
            });

            socket.on('connect_error', (error) => {
                log(`Connection error: ${error.message}`, 'error');
            });

            socket.on('server_response', (data) => {
                log(`Server response: ${data.message}`, 'success');
            });
        });

        disconnectBtn.addEventListener('click', () => {
            if (socket) {
                socket.disconnect();
                log('Manually disconnected');
                connectBtn.disabled = false;
                disconnectBtn.disabled = true;
                sendBtn.disabled = true;
            }
        });

        sendBtn.addEventListener('click', () => {
            if (socket && socket.connected) {
                log('Sending test message');
                socket.emit('test_message', { text: 'Hello from browser!' });
            }
        });

        log('Page loaded. Click "Connect" to start WebSocket test.');
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@socketio.on('connect')
def handle_connect():
    logger.info("Client connected")
    socketio.emit('server_response', {'message': 'Connected to server'})

@socketio.on('disconnect')
def handle_disconnect():
    logger.info("Client disconnected")

@socketio.on('test_message')
def handle_test_message(data):
    logger.info(f"Received test message: {data}")
    socketio.emit('server_response', {'message': f'Server received: {data}'})

if __name__ == '__main__':
    logger.info("Starting WebSocket Test Server")
    
    # If eventlet is available, monkey patch
    if HAS_EVENTLET:
        import eventlet
        eventlet.monkey_patch()
    elif HAS_GEVENT:
        import gevent.monkey
        gevent.monkey.patch_all()
    
    logger.info("WebSocket Test Server running at http://localhost:5000")
    socketio.run(app, debug=True, host='0.0.0.0', port=5000, allow_unsafe_werkzeug=True)