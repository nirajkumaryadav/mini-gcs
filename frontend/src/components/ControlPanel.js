import React, { useState } from 'react';

const ControlPanel = ({ isConnected, sendCommand, homePosition }) => {
  const [takeoffAltitude, setTakeoffAltitude] = useState(10);
  const [gotoLat, setGotoLat] = useState('');
  const [gotoLon, setGotoLon] = useState('');
  const [gotoAlt, setGotoAlt] = useState(20);
  const [waypoints, setWaypoints] = useState([]);
  const [newWaypointLat, setNewWaypointLat] = useState('');
  const [newWaypointLon, setNewWaypointLon] = useState('');
  const [newWaypointAlt, setNewWaypointAlt] = useState(20);

  // Handle takeoff command
  const handleTakeoff = () => {
    sendCommand('takeoff', { altitude: takeoffAltitude });
  };

  // Handle goto command
  const handleGoto = () => {
    if (gotoLat && gotoLon) {
      sendCommand('goto', {
        lat: parseFloat(gotoLat),
        lon: parseFloat(gotoLon),
        alt: parseFloat(gotoAlt)
      });
    }
  };

  // Handle return to home command
  const handleRTH = () => {
    sendCommand('rth');
  };

  // Add waypoint to list
  const handleAddWaypoint = () => {
    if (newWaypointLat && newWaypointLon) {
      const waypoint = {
        id: Date.now(),
        lat: parseFloat(newWaypointLat),
        lon: parseFloat(newWaypointLon),
        alt: parseFloat(newWaypointAlt)
      };
      
      setWaypoints([...waypoints, waypoint]);
      setNewWaypointLat('');
      setNewWaypointLon('');
    }
  };

  // Remove waypoint from list
  const handleRemoveWaypoint = (id) => {
    setWaypoints(waypoints.filter(wp => wp.id !== id));
  };

  // Clear all waypoints
  const handleClearWaypoints = () => {
    setWaypoints([]);
  };

  // Start waypoint mission
  const handleStartMission = () => {
    sendCommand('mission', { waypoints });
  };

  return (
    <div className="panel control-panel">
      <h2>Mission Control</h2>
      
      <div className="control-group">
        <h3>Basic Commands</h3>
        
        <div className="control-row">
          <input
            type="number"
            className="control-input"
            value={takeoffAltitude}
            onChange={(e) => setTakeoffAltitude(parseFloat(e.target.value))}
            placeholder="Altitude (m)"
            min="1"
            max="100"
            disabled={!isConnected}
          />
          <button
            className="button"
            onClick={handleTakeoff}
            disabled={!isConnected}
          >
            Takeoff
          </button>
        </div>
        
        <div className="control-row">
          <button
            className="button secondary"
            onClick={handleRTH}
            disabled={!isConnected || !homePosition}
          >
            Return to Home
          </button>
        </div>
      </div>
      
      <div className="control-group">
        <h3>Go to Position</h3>
        
        <div className="control-row">
          <input
            type="text"
            className="control-input"
            value={gotoLat}
            onChange={(e) => setGotoLat(e.target.value)}
            placeholder="Latitude"
            disabled={!isConnected}
          />
        </div>
        
        <div className="control-row">
          <input
            type="text"
            className="control-input"
            value={gotoLon}
            onChange={(e) => setGotoLon(e.target.value)}
            placeholder="Longitude"
            disabled={!isConnected}
          />
        </div>
        
        <div className="control-row">
          <input
            type="number"
            className="control-input"
            value={gotoAlt}
            onChange={(e) => setGotoAlt(parseFloat(e.target.value))}
            placeholder="Altitude (m)"
            min="1"
            max="100"
            disabled={!isConnected}
          />
          <button
            className="button"
            onClick={handleGoto}
            disabled={!isConnected || !gotoLat || !gotoLon}
          >
            Go
          </button>
        </div>
      </div>
      
      <div className="control-group">
        <h3>Waypoint Mission</h3>
        
        <div className="control-row">
          <input
            type="text"
            className="control-input"
            value={newWaypointLat}
            onChange={(e) => setNewWaypointLat(e.target.value)}
            placeholder="Latitude"
            disabled={!isConnected}
          />
        </div>
        
        <div className="control-row">
          <input
            type="text"
            className="control-input"
            value={newWaypointLon}
            onChange={(e) => setNewWaypointLon(e.target.value)}
            placeholder="Longitude"
            disabled={!isConnected}
          />
        </div>
        
        <div className="control-row">
          <input
            type="number"
            className="control-input"
            value={newWaypointAlt}
            onChange={(e) => setNewWaypointAlt(parseFloat(e.target.value))}
            placeholder="Altitude (m)"
            min="1"
            max="100"
            disabled={!isConnected}
          />
          <button
            className="button"
            onClick={handleAddWaypoint}
            disabled={!isConnected || !newWaypointLat || !newWaypointLon}
          >
            Add
          </button>
        </div>
        
        {waypoints.length > 0 && (
          <>
            <div style={{ maxHeight: '150px', overflowY: 'auto', marginTop: '10px' }}>
              {waypoints.map((wp, index) => (
                <div key={wp.id} style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '5px' }}>
                  <div>
                    {index + 1}. ({wp.lat.toFixed(5)}, {wp.lon.toFixed(5)}, {wp.alt}m)
                  </div>
                  <button
                    onClick={() => handleRemoveWaypoint(wp.id)}
                    style={{ border: 'none', background: 'none', color: 'red', cursor: 'pointer' }}
                  >
                    X
                  </button>
                </div>
              ))}
            </div>
            
            <div className="control-row" style={{ marginTop: '10px' }}>
              <button
                className="button"
                onClick={handleStartMission}
                disabled={!isConnected}
              >
                Start Mission
              </button>
              <button
                className="button danger"
                onClick={handleClearWaypoints}
                style={{ marginLeft: '10px' }}
              >
                Clear All
              </button>
            </div>
          </>
        )}
      </div>
    </div>
  );
};

export default ControlPanel;