import React from 'react';

const TelemetryPanel = ({ telemetry }) => {
  // Helper function to convert radians to degrees
  const radToDeg = (rad) => {
    return rad * (180.0 / Math.PI);
  };

  // Format numbers to have 2 decimal places
  const formatNumber = (value) => {
    return value !== null && value !== undefined ? value.toFixed(2) : 'N/A';
  };

  return (
    <div className="panel telemetry-panel">
      <h2>Telemetry</h2>
      
      <div className="telemetry-group">
        <h3>Position</h3>
        <div className="telemetry-item">
          <span className="telemetry-label">Latitude:</span>
          <span>{telemetry.position.lat ? formatNumber(telemetry.position.lat) : 'N/A'}</span>
        </div>
        <div className="telemetry-item">
          <span className="telemetry-label">Longitude:</span>
          <span>{telemetry.position.lon ? formatNumber(telemetry.position.lon) : 'N/A'}</span>
        </div>
        <div className="telemetry-item">
          <span className="telemetry-label">Altitude:</span>
          <span>{telemetry.position.alt ? `${formatNumber(telemetry.position.alt)} m` : 'N/A'}</span>
        </div>
      </div>
      
      <div className="telemetry-group">
        <h3>Attitude</h3>
        <div className="telemetry-item">
          <span className="telemetry-label">Roll:</span>
          <span>{`${formatNumber(radToDeg(telemetry.attitude.roll))}°`}</span>
        </div>
        <div className="telemetry-item">
          <span className="telemetry-label">Pitch:</span>
          <span>{`${formatNumber(radToDeg(telemetry.attitude.pitch))}°`}</span>
        </div>
        <div className="telemetry-item">
          <span className="telemetry-label">Yaw:</span>
          <span>{`${formatNumber(radToDeg(telemetry.attitude.yaw))}°`}</span>
        </div>
        <div className="telemetry-item">
          <span className="telemetry-label">Heading:</span>
          <span>{`${formatNumber(telemetry.heading)}°`}</span>
        </div>
      </div>
      
      <div className="telemetry-group">
        <h3>Speed</h3>
        <div className="telemetry-item">
          <span className="telemetry-label">Airspeed:</span>
          <span>{`${formatNumber(telemetry.speed.airspeed)} m/s`}</span>
        </div>
        <div className="telemetry-item">
          <span className="telemetry-label">Groundspeed:</span>
          <span>{`${formatNumber(telemetry.speed.groundspeed)} m/s`}</span>
        </div>
      </div>
      
      <div className="telemetry-group">
        <h3>Battery</h3>
        <div className="telemetry-item">
          <span className="telemetry-label">Voltage:</span>
          <span>{`${formatNumber(telemetry.battery.voltage)} V`}</span>
        </div>
        <div className="telemetry-item">
          <span className="telemetry-label">Current:</span>
          <span>{`${formatNumber(telemetry.battery.current)} A`}</span>
        </div>
        <div className="telemetry-item">
          <span className="telemetry-label">Remaining:</span>
          <span>{`${formatNumber(telemetry.battery.percentage)}%`}</span>
        </div>
      </div>
    </div>
  );
};

export default TelemetryPanel;