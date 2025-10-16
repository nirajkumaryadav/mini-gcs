# WebSocket Troubleshooting Guide for mini-gcs

## Overview

This guide helps you resolve WebSocket connectivity issues in your mini-gcs application. WebSockets provide real-time, bidirectional communication between the frontend and backend, essential for drone control and telemetry.

## Diagnostic Tools

Two diagnostic tools have been created to help you verify and troubleshoot WebSocket connections:

1. **test_websocket_connection.bat** - Tests your system's WebSocket capabilities
2. **setup_websocket_support.bat** - Configures your application for WebSocket support

## Common WebSocket Issues and Solutions

### 1. WebSocket Connection Failing, Falling Back to Polling

**Symptoms:**

- Slow or delayed responses
- Console logs showing "Transport error" or "WebSocket connection failed"
- Socket.IO falling back to long-polling

**Solutions:**

- Ensure your network allows WebSocket connections (port 443 for secure, 80 for non-secure)
- Check for proxy or firewall restrictions blocking WebSocket traffic
- Try using a secure WebSocket connection (wss:// instead of ws://)
- Make sure your backend server supports WebSocket properly

### 2. CORS (Cross-Origin Resource Sharing) Issues

**Symptoms:**

- Console errors mentioning "Access-Control-Allow-Origin"
- WebSocket connections failing with CORS errors

**Solutions:**

- Configure proper CORS settings in your Flask backend:
  ```python
  socketio = SocketIO(app, cors_allowed_origins="*")
  ```
- For production, specify exact origins instead of "\*"

### 3. Backend WebSocket Support Issues

**Symptoms:**

- Backend logs showing "WebSocket transport not available"
- Socket.IO falling back to polling despite frontend configuration

**Solutions:**

- Install required dependencies:
  ```
  pip install eventlet gevent simple-websocket
  ```
- Use proper monkey patching in your backend:
  ```python
  import eventlet
  eventlet.monkey_patch()
  ```

### 4. Frontend Socket.IO Configuration

**Symptoms:**

- WebSocket not being used as the transport
- Automatic reconnection not working

**Solutions:**

- Configure Socket.IO client to prioritize WebSocket:
  ```javascript
  const socket = io("http://localhost:5000", {
    transports: ["websocket", "polling"],
    upgrade: true,
    reconnection: true,
    reconnectionAttempts: 5,
  });
  ```

## Testing Your WebSocket Connection

1. Run `test_websocket_connection.bat`
2. Observe the connection type in the browser
3. Check if WebSocket is being used as the transport

If WebSocket is not working, the diagnostic tool will provide details on what's failing.

## Setting Up WebSocket Support

1. Run `setup_websocket_support.bat`
2. This will:
   - Install necessary Python packages
   - Configure your application to use WebSocket
   - Create a startup script with WebSocket support

## Advanced Troubleshooting

### Network and Proxy Issues

WebSocket connections can be blocked by:

- Corporate firewalls
- Proxy servers
- Network security policies

Try:

- Using a secure WebSocket connection (wss://)
- Configuring your proxy to allow WebSocket traffic
- Testing on a different network

### Browser Compatibility

Most modern browsers support WebSocket, but there may be limitations:

- Older browsers may not support WebSockets
- Some mobile browsers have limitations
- Browser extensions might interfere with WebSocket connections

### Server Configuration

For production deployment:

- Use a proper WSGI server with WebSocket support (Gunicorn+Eventlet, uWSGI)
- Configure your reverse proxy (Nginx, Apache) to properly handle WebSocket connections
- Set appropriate timeouts for long-lived connections

## Need More Help?

If you're still experiencing issues after trying these solutions:

1. Run the diagnostic tool and save the results
2. Check your server logs for specific error messages
3. Review your network configuration for potential WebSocket blocking

## References

- [Socket.IO Documentation](https://socket.io/docs/v4/)
- [Flask-SocketIO Documentation](https://flask-socketio.readthedocs.io/)
- [WebSocket API Specification](https://developer.mozilla.org/en-US/docs/Web/API/WebSockets_API)
