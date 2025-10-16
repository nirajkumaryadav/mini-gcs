import React, { useRef, useEffect, useState } from 'react';
import mapboxgl from 'mapbox-gl';

// Use a public Mapbox token for demonstration purposes
// In production, you should use your own token stored in environment variables
mapboxgl.accessToken = 'pk.eyJ1IjoibWFwYm94IiwiYSI6ImNpejY4M29iazA2Z2gycXA4N2pmbDZmangifQ.-g_vE53SD2WrJ6tFX7QHmA';

const MapView = ({ position, heading, homePosition, addNotification, sendCommand }) => {
  const mapContainer = useRef(null);
  const map = useRef(null);
  const droneMarker = useRef(null);
  const homeMarker = useRef(null);
  const dronePathSource = useRef(null);
  const dronePath = useRef([]);
  
  const [lng, setLng] = useState(-122.4194);
  const [lat, setLat] = useState(37.7749);
  const [zoom, setZoom] = useState(13);
  const [clickCoordinates, setClickCoordinates] = useState(null);

  // Initialize map
  useEffect(() => {
    if (map.current) return; // only initialize once
    
    map.current = new mapboxgl.Map({
      container: mapContainer.current,
      style: 'mapbox://styles/mapbox/satellite-streets-v12',
      center: [lng, lat],
      zoom: zoom,
      pitch: 45, // tilt the map for better 3D visualization
      attributionControl: false
    });
    
    // Add navigation controls
    map.current.addControl(new mapboxgl.NavigationControl(), 'top-right');
    map.current.addControl(new mapboxgl.ScaleControl(), 'bottom-left');
    map.current.addControl(new mapboxgl.AttributionControl({ compact: true }), 'bottom-right');

    // Wait for map to load before adding sources and layers
    map.current.on('load', () => {
      // Add drone path source
      map.current.addSource('drone-path', {
        type: 'geojson',
        data: {
          type: 'Feature',
          properties: {},
          geometry: {
            type: 'LineString',
            coordinates: []
          }
        }
      });
      
      dronePathSource.current = map.current.getSource('drone-path');
      
      // Add drone path layer
      map.current.addLayer({
        id: 'drone-path-layer',
        type: 'line',
        source: 'drone-path',
        layout: {
          'line-join': 'round',
          'line-cap': 'round'
        },
        paint: {
          'line-color': '#0077CC',
          'line-width': 3,
          'line-opacity': 0.8
        }
      });
      
      // Create custom drone marker element
      const droneEl = document.createElement('div');
      droneEl.className = 'drone-marker';
      
      // Add drone marker
      droneMarker.current = new mapboxgl.Marker({
        element: droneEl,
        rotationAlignment: 'map',
        pitchAlignment: 'auto'
      })
        .setLngLat([lng, lat])
        .setPopup(new mapboxgl.Popup({ offset: 25 }).setText('Drone'))
        .addTo(map.current);
      
      // Create custom home marker element
      const homeEl = document.createElement('div');
      homeEl.className = 'home-marker';
      
      // Add home marker (initially hidden)
      homeMarker.current = new mapboxgl.Marker({
        element: homeEl,
        rotationAlignment: 'map',
        pitchAlignment: 'auto'
      });
    });
    
    // Handle map click event for setting waypoints or go-to points
    map.current.on('click', (e) => {
      const coordinates = e.lngLat;
      setClickCoordinates(coordinates);
      
      new mapboxgl.Popup()
        .setLngLat(coordinates)
        .setHTML(
          `<p>Lat: ${coordinates.lat.toFixed(6)}<br />Lon: ${coordinates.lng.toFixed(6)}</p>
           <button id="goto-btn">Go to point</button>`
        )
        .addTo(map.current);
      
      // Add click event for the go-to button
      document.getElementById('goto-btn').addEventListener('click', () => {
        sendCommand('goto', {
          lat: coordinates.lat,
          lon: coordinates.lng,
          alt: 20 // Default altitude
        });
      });
    });
    
    return () => map.current.remove(); // cleanup on unmount
  }, [lng, lat, zoom, sendCommand]);

  // Update drone position on map when telemetry data changes
  useEffect(() => {
    if (!map.current || !droneMarker.current) return;
    
    if (position.lat && position.lon) {
      // Update drone marker position and rotation
      droneMarker.current
        .setLngLat([position.lon, position.lat])
        .setRotation(heading || 0);
      
      // Add position to path
      dronePath.current.push([position.lon, position.lat]);
      
      // Update drone path on the map
      if (dronePathSource.current) {
        dronePathSource.current.setData({
          type: 'Feature',
          properties: {},
          geometry: {
            type: 'LineString',
            coordinates: dronePath.current
          }
        });
      }
      
      // Center map on drone if it's out of view
      const bounds = map.current.getBounds();
      if (!bounds.contains([position.lon, position.lat])) {
        map.current.setCenter([position.lon, position.lat]);
        addNotification('Map centered on drone position');
      }
    }
  }, [position, heading, addNotification]);

  // Update home position when it changes
  useEffect(() => {
    if (!map.current || !homeMarker.current) return;
    
    if (homePosition && homePosition.lat && homePosition.lon) {
      homeMarker.current
        .setLngLat([homePosition.lon, homePosition.lat])
        .addTo(map.current);
      
      // Set map center on first position update
      if (dronePath.current.length === 0) {
        map.current.setCenter([homePosition.lon, homePosition.lat]);
        map.current.setZoom(18); // zoom in to a closer view
        addNotification('Map centered on home position');
      }
    }
  }, [homePosition, addNotification]);

  return (
    <>
      <div ref={mapContainer} style={{ width: '100%', height: '100%' }} />
      {clickCoordinates && (
        <div style={{ 
          position: 'absolute', 
          bottom: '10px', 
          left: '10px', 
          backgroundColor: 'white', 
          padding: '10px',
          borderRadius: '4px',
          boxShadow: '0 0 10px rgba(0,0,0,0.1)'
        }}>
          Selected: {clickCoordinates.lat.toFixed(6)}, {clickCoordinates.lng.toFixed(6)}
        </div>
      )}
    </>
  );
};

export default MapView;