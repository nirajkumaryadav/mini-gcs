import React from 'react';

const ConnectionStatus = ({ status }) => {
  let statusClass;
  
  switch (status) {
    case 'Connected':
      statusClass = 'connected';
      break;
    case 'Connecting':
      statusClass = 'connecting';
      break;
    default:
      statusClass = 'disconnected';
  }
  
  return (
    <div className={`connection-status ${statusClass}`}>
      <span className="status-indicator">●</span>
      <span className="status-text">{status}</span>
    </div>
  );
};

export default ConnectionStatus;