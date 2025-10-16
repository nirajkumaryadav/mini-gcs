import React, { useState, useEffect } from 'react';
import io from 'socket.io-client';
import MapView from './components/MapView';
import ConnectionStatus from './components/ConnectionStatus';
import TelemetryPanel from './components/TelemetryPanel';
import ControlPanel from './components/ControlPanel';

const SOCKET_SERVER_URL = process.env.REACT_APP_SOCKET_URL || 'http://localhost:5000';

function App() {
  // State variables
  const [socket, setSocket] = useState(null);
  const [connectionStatus, setConnectionStatus] = useState('Disconnected');
  const [telemetry, setTelemetry] = useState({
    position: { lat: null, lon: null, alt: null },
    attitude: { roll: 0, pitch: 0, yaw: 0 },
    speed: { airspeed: 0, groundspeed: 0 },
    heading: 0,
    battery: { voltage: 0, current: 0, percentage: 0 }
  });
  const [homePosition, setHomePosition] = useState(null);
  const [notifications, setNotifications] = useState([]);

  // Initialize socket connection
  useEffect(() => {
    console.log('Connecting to server:', SOCKET_SERVER_URL);
    
    const newSocket = io(SOCKET_SERVER_URL, {
      reconnection: true,
      reconnectionAttempts: 10,
      reconnectionDelay: 1000,
      reconnectionDelayMax: 5000,
      timeout: 20000,
      autoConnect: true,
      transports: ['websocket', 'polling'],  // Try WebSocket first, fall back to polling
      upgrade: true,                        // Allow transport upgrade
      withCredentials: false,                // No need for credentials
      forceNew: true
    });
    
    setSocket(newSocket);
    
    // Enhanced logging for connection events
    newSocket.on('connect', () => {
      console.log('Socket connected successfully!');
      console.log('Transport type:', newSocket.io.engine.transport.name);
      setConnectionStatus('Connected');
      addNotification('Connected to server via ' + newSocket.io.engine.transport.name);
      
      // Log when transport changes (e.g., from polling to websocket)
      newSocket.io.engine.on("upgrade", () => {
        console.log('Transport upgraded to', newSocket.io.engine.transport.name);
        addNotification('Connection upgraded to ' + newSocket.io.engine.transport.name);
      });
    });
    
    newSocket.on('connect_error', (error) => {
      console.log('Socket connection error:', error);
      setConnectionStatus('Error');
    });
    
    // Clean up socket on unmount
    return () => {
      newSocket.disconnect();
    };
  }, []);

  // Set up socket event listeners
  useEffect(() => {
    if (!socket) return;
    
    // Connection status updates
    socket.on('connection_status', (data) => {
      setConnectionStatus(data.status);
      addNotification(`Connection status: ${data.status}`);
    });
    
    // Telemetry data updates
    socket.on('telemetry', (data) => {
      if (data.type === 'GLOBAL_POSITION_INT') {
        setTelemetry(prevState => ({
          ...prevState,
          position: {
            lat: data.lat,
            lon: data.lon,
            alt: data.alt
          }
        }));
        
        // Set home position if not already set
        if (!homePosition && data.lat && data.lon) {
          setHomePosition({ lat: data.lat, lon: data.lon, alt: data.alt });
        }
      }
      else if (data.type === 'VFR_HUD') {
        setTelemetry(prevState => ({
          ...prevState,
          speed: {
            airspeed: data.airspeed,
            groundspeed: data.groundspeed
          },
          heading: data.heading
        }));
      }
      else if (data.type === 'ATTITUDE') {
        setTelemetry(prevState => ({
          ...prevState,
          attitude: {
            roll: data.roll,
            pitch: data.pitch,
            yaw: data.yaw
          }
        }));
      }
      else if (data.type === 'SYS_STATUS') {
        setTelemetry(prevState => ({
          ...prevState,
          battery: {
            voltage: data.voltage_battery,
            current: data.current_battery,
            percentage: data.battery_remaining
          }
        }));
      }
    });
    
    // Command status updates
    socket.on('command_status', (data) => {
      addNotification(`Command ${data.command}: ${data.status === 'success' ? 'Success' : 'Failed'} - ${data.message}`);
    });
    
    // Connection error handling
    socket.on('connect_error', (err) => {
      console.error('Socket connection error:', err);
      setConnectionStatus('Error');
      addNotification(`Connection error: ${err.message}`);
    });
    
    socket.on('reconnect', (attempt) => {
      console.log(`Reconnected after ${attempt} attempts`);
      setConnectionStatus('Connected');
      addNotification(`Reconnected after ${attempt} attempts`);
    });
    
    socket.on('disconnect', (reason) => {
      console.log(`Disconnected: ${reason}`);
      setConnectionStatus('Disconnected');
      addNotification(`Disconnected: ${reason}`);
    });

  }, [socket, homePosition]);

  // Helper function to add notifications
  const addNotification = (message) => {
    const timestamp = new Date().toLocaleTimeString();
    setNotifications(prev => [...prev.slice(-9), { message, timestamp }]);
  };

  // Connect to drone
  const handleConnect = () => {
    if (socket) {
      socket.emit('connect_drone');
      setConnectionStatus('Connecting');
      addNotification('Connecting to drone...');
    }
  };

  // Disconnect from drone
  const handleDisconnect = () => {
    if (socket) {
      socket.emit('disconnect_drone');
      addNotification('Disconnecting from drone...');
    }
  };

  // Send command to drone
  const sendCommand = (command, params = {}) => {
    if (socket && connectionStatus === 'Connected') {
      socket.emit('command', { command, params });
      addNotification(`Sending command: ${command}`);
    } else {
      addNotification('Cannot send command: Not connected to drone');
    }
  };

  return (
    <div className="app-container">
      <header className="header">
        <h1>Zebu Mini GCS</h1>
        <ConnectionStatus status={connectionStatus} />
      </header>
      
      <div className="main-content">
        <div className="map-container panel">
          <MapView 
            position={telemetry.position} 
            heading={telemetry.heading} 
            homePosition={homePosition}
            addNotification={addNotification}
            sendCommand={sendCommand}
          />
        </div>
        
        <div className="sidebar">
          <div className="panel">
            <h2>Connection</h2>
            <div>
              {connectionStatus !== 'Connected' ? (
                <button className="button" onClick={handleConnect}>Connect</button>
              ) : (
                <button className="button danger" onClick={handleDisconnect}>Disconnect</button>
              )}
            </div>
          </div>
          
          <TelemetryPanel telemetry={telemetry} />
          
          <ControlPanel 
            isConnected={connectionStatus === 'Connected'} 
            sendCommand={sendCommand}
            homePosition={homePosition}
          />
          
          <div className="panel">
            <h2>Notifications</h2>
            <div style={{ maxHeight: '200px', overflowY: 'auto' }}>
              {notifications.map((notification, index) => (
                <div key={index} style={{ marginBottom: '5px' }}>
                  <small>{notification.timestamp}</small>: {notification.message}
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;