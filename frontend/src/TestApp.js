import React, { useState, useEffect } from 'react';
import io from 'socket.io-client';

const SOCKET_SERVER_URL = 'http://localhost:5000';

function TestApp() {
  const [socket, setSocket] = useState(null);
  const [connected, setConnected] = useState(false);
  const [messages, setMessages] = useState([]);
  const [inputMessage, setInputMessage] = useState('');

  // Initialize socket connection
  useEffect(() => {
    console.log('Connecting to server:', SOCKET_SERVER_URL);
    
    const newSocket = io(SOCKET_SERVER_URL, {
      reconnection: true,
      reconnectionAttempts: 5,
      reconnectionDelay: 1000,
      transports: ['polling', 'websocket']  // Try polling first, then WebSocket
    });
    
    setSocket(newSocket);
    
    // Socket event listeners
    newSocket.on('connect', () => {
      console.log('Connected to server');
      setConnected(true);
      addMessage('System', 'Connected to server');
    });
    
    newSocket.on('disconnect', () => {
      console.log('Disconnected from server');
      setConnected(false);
      addMessage('System', 'Disconnected from server');
    });
    
    newSocket.on('server_message', (data) => {
      console.log('Received message:', data);
      addMessage('Server', data.message);
    });
    
    newSocket.on('server_response', (data) => {
      console.log('Received response:', data);
      addMessage('Server', data.response);
    });
    
    newSocket.on('connect_error', (error) => {
      console.log('Connection error:', error);
      addMessage('System', `Connection error: ${error.message}`);
    });
    
    // Clean up on unmount
    return () => {
      newSocket.disconnect();
    };
  }, []);
  
  // Add a message to the messages array
  const addMessage = (sender, text) => {
    setMessages(prev => [...prev, { sender, text, time: new Date().toLocaleTimeString() }]);
  };
  
  // Send a message to the server
  const sendMessage = () => {
    if (socket && inputMessage.trim() !== '') {
      socket.emit('test_message', inputMessage);
      addMessage('You', inputMessage);
      setInputMessage('');
    }
  };
  
  return (
    <div style={{ maxWidth: '600px', margin: '0 auto', padding: '20px' }}>
      <h1>WebSocket Test Client</h1>
      
      <div style={{ marginBottom: '20px' }}>
        <p>Status: <span style={{ color: connected ? 'green' : 'red', fontWeight: 'bold' }}>
          {connected ? 'Connected' : 'Disconnected'}
        </span></p>
        <p>Server URL: {SOCKET_SERVER_URL}</p>
      </div>
      
      <div style={{ marginBottom: '20px' }}>
        <h2>Send Message</h2>
        <div style={{ display: 'flex' }}>
          <input
            type="text"
            value={inputMessage}
            onChange={(e) => setInputMessage(e.target.value)}
            onKeyPress={(e) => e.key === 'Enter' && sendMessage()}
            style={{ flex: 1, padding: '10px', marginRight: '10px' }}
            placeholder="Type a message..."
            disabled={!connected}
          />
          <button 
            onClick={sendMessage}
            style={{ padding: '10px 20px' }}
            disabled={!connected}
          >
            Send
          </button>
        </div>
      </div>
      
      <div>
        <h2>Messages</h2>
        <div style={{ 
          border: '1px solid #ccc', 
          borderRadius: '5px', 
          padding: '10px',
          height: '300px',
          overflowY: 'auto'
        }}>
          {messages.length === 0 ? (
            <p style={{ color: '#888', textAlign: 'center' }}>No messages yet</p>
          ) : (
            messages.map((msg, index) => (
              <div key={index} style={{ marginBottom: '10px' }}>
                <strong style={{ color: msg.sender === 'You' ? 'blue' : msg.sender === 'Server' ? 'green' : 'gray' }}>
                  {msg.sender}
                </strong> ({msg.time}): {msg.text}
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
}

export default TestApp;