"""
Drone Control Module - Interface for sending commands to a drone through MAVLink
"""
from pymavlink import mavutil
import logging
import time

# Configure logging
logger = logging.getLogger(__name__)

class DroneControl:
    def __init__(self, connection=None):
        self.connection = connection
        self.home_position = None
        self.is_simulation = True

    def set_connection(self, connection):
        """Set the MAVLink connection object"""
        self.connection = connection
        self.is_simulation = False

    def arm(self):
        """Arm the drone"""
        if self.is_simulation:
            logger.info("SIMULATION: Arming drone")
            return True
            
        if not self.connection:
            logger.error("No connection established")
            return False
            
        # Send arming command
        self.connection.mav.command_long_send(
            self.connection.target_system,
            self.connection.target_component,
            mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM,
            0,  # Confirmation
            1,  # ARM
            0, 0, 0, 0, 0, 0  # Unused parameters
        )
        
        # Wait for ACK
        ack = self.connection.recv_match(type='COMMAND_ACK', blocking=True, timeout=3)
        if ack and ack.result == mavutil.mavlink.MAV_RESULT_ACCEPTED:
            logger.info("Drone armed successfully")
            return True
        else:
            logger.error("Arming failed")
            return False

    def disarm(self):
        """Disarm the drone"""
        if self.is_simulation:
            logger.info("SIMULATION: Disarming drone")
            return True
            
        if not self.connection:
            logger.error("No connection established")
            return False
            
        # Send disarming command
        self.connection.mav.command_long_send(
            self.connection.target_system,
            self.connection.target_component,
            mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM,
            0,  # Confirmation
            0,  # DISARM
            0, 0, 0, 0, 0, 0  # Unused parameters
        )
        
        # Wait for ACK
        ack = self.connection.recv_match(type='COMMAND_ACK', blocking=True, timeout=3)
        if ack and ack.result == mavutil.mavlink.MAV_RESULT_ACCEPTED:
            logger.info("Drone disarmed successfully")
            return True
        else:
            logger.error("Disarming failed")
            return False

    def takeoff(self, altitude=10):
        """Command the drone to takeoff to the specified altitude"""
        if self.is_simulation:
            logger.info(f"SIMULATION: Taking off to {altitude}m altitude")
            return True
            
        if not self.connection:
            logger.error("No connection established")
            return False
            
        # Set takeoff mode
        self.connection.mav.command_long_send(
            self.connection.target_system,
            self.connection.target_component,
            mavutil.mavlink.MAV_CMD_NAV_TAKEOFF,
            0,  # Confirmation
            0, 0, 0, 0, 0, 0,  # Unused parameters
            altitude  # Target altitude
        )
        
        # Wait for ACK
        ack = self.connection.recv_match(type='COMMAND_ACK', blocking=True, timeout=3)
        if ack and ack.result == mavutil.mavlink.MAV_RESULT_ACCEPTED:
            logger.info(f"Takeoff command accepted, target altitude: {altitude}m")
            return True
        else:
            logger.error("Takeoff command failed")
            return False

    def goto(self, lat, lon, alt):
        """Command the drone to go to the specified position"""
        if self.is_simulation:
            logger.info(f"SIMULATION: Going to position lat={lat}, lon={lon}, alt={alt}m")
            return True
            
        if not self.connection:
            logger.error("No connection established")
            return False
            
        # Set the MAVLink message for position target
        self.connection.mav.mission_item_int_send(
            self.connection.target_system,
            self.connection.target_component,
            0,  # Sequence number
            mavutil.mavlink.MAV_FRAME_GLOBAL_RELATIVE_ALT,
            mavutil.mavlink.MAV_CMD_NAV_WAYPOINT,
            2,  # Current waypoint
            1,  # Auto continue
            0, 0, 0, 0,  # Unused parameters
            int(lat * 1e7),  # Latitude (scaled)
            int(lon * 1e7),  # Longitude (scaled)
            alt  # Altitude
        )
        
        logger.info(f"Sent goto command: lat={lat}, lon={lon}, alt={alt}m")
        return True

    def return_to_home(self):
        """Command the drone to return to launch position"""
        if self.is_simulation:
            logger.info("SIMULATION: Returning to home position")
            return True
            
        if not self.connection:
            logger.error("No connection established")
            return False
            
        # Set return to launch mode
        self.connection.mav.command_long_send(
            self.connection.target_system,
            self.connection.target_component,
            mavutil.mavlink.MAV_CMD_NAV_RETURN_TO_LAUNCH,
            0,  # Confirmation
            0, 0, 0, 0, 0, 0, 0  # Unused parameters
        )
        
        # Wait for ACK
        ack = self.connection.recv_match(type='COMMAND_ACK', blocking=True, timeout=3)
        if ack and ack.result == mavutil.mavlink.MAV_RESULT_ACCEPTED:
            logger.info("Return to home command accepted")
            return True
        else:
            logger.error("Return to home command failed")
            return False

    def set_home_position(self, lat, lon, alt):
        """Set the home position for the drone"""
        self.home_position = {'lat': lat, 'lon': lon, 'alt': alt}
        logger.info(f"Home position set to lat={lat}, lon={lon}, alt={alt}m")
        
        if not self.is_simulation and self.connection:
            # Set home position using MAVLink
            self.connection.mav.command_long_send(
                self.connection.target_system,
                self.connection.target_component,
                mavutil.mavlink.MAV_CMD_DO_SET_HOME,
                0,  # Confirmation
                0,  # Use current position = 1, Use specified position = 0
                0,  # Unused parameter
                0,  # Unused parameter
                0,  # Unused parameter
                lat,  # Latitude
                lon,  # Longitude
                alt   # Altitude
            )
        
        return True

    def add_waypoint_mission(self, waypoints):
        """Add a series of waypoints for the drone to follow
        
        waypoints: List of dicts, each containing 'lat', 'lon', 'alt'
        """
        if self.is_simulation:
            logger.info(f"SIMULATION: Adding {len(waypoints)} waypoints to mission")
            return True
            
        if not self.connection:
            logger.error("No connection established")
            return False
        
        # Clear current mission
        self.connection.mav.mission_clear_all_send(
            self.connection.target_system,
            self.connection.target_component
        )
        
        # Wait for ACK
        ack = self.connection.recv_match(type='MISSION_ACK', blocking=True, timeout=3)
        if not ack or ack.type != mavutil.mavlink.MAV_MISSION_ACCEPTED:
            logger.error("Failed to clear mission")
            return False
        
        # Send mission count
        self.connection.mav.mission_count_send(
            self.connection.target_system,
            self.connection.target_component,
            len(waypoints)
        )
        
        # Send each waypoint
        for i, wp in enumerate(waypoints):
            # Wait for request
            msg = self.connection.recv_match(type='MISSION_REQUEST', blocking=True, timeout=3)
            if not msg:
                logger.error(f"No mission request received for waypoint {i}")
                return False
            
            # Send waypoint
            self.connection.mav.mission_item_int_send(
                self.connection.target_system,
                self.connection.target_component,
                i,  # Sequence number
                mavutil.mavlink.MAV_FRAME_GLOBAL_RELATIVE_ALT,
                mavutil.mavlink.MAV_CMD_NAV_WAYPOINT,
                0,  # Current waypoint (0 = not current)
                1,  # Auto continue
                0, 0, 0, 0,  # Parameters (unused)
                int(wp['lat'] * 1e7),  # Latitude (scaled)
                int(wp['lon'] * 1e7),  # Longitude (scaled)
                wp['alt']  # Altitude
            )
        
        # Wait for mission acceptance
        ack = self.connection.recv_match(type='MISSION_ACK', blocking=True, timeout=3)
        if not ack or ack.type != mavutil.mavlink.MAV_MISSION_ACCEPTED:
            logger.error("Mission not accepted")
            return False
        
        logger.info(f"Mission with {len(waypoints)} waypoints uploaded successfully")
        return True

    def start_mission(self):
        """Start the uploaded mission"""
        if self.is_simulation:
            logger.info("SIMULATION: Starting mission")
            return True
            
        if not self.connection:
            logger.error("No connection established")
            return False
        
        # Set mode to AUTO
        self.connection.mav.command_long_send(
            self.connection.target_system,
            self.connection.target_component,
            mavutil.mavlink.MAV_CMD_DO_SET_MODE,
            0,  # Confirmation
            mavutil.mavlink.MAV_MODE_FLAG_CUSTOM_MODE_ENABLED,
            4,  # AUTO mode
            0, 0, 0, 0, 0  # Unused parameters
        )
        
        # Wait for ACK
        ack = self.connection.recv_match(type='COMMAND_ACK', blocking=True, timeout=3)
        if ack and ack.result == mavutil.mavlink.MAV_RESULT_ACCEPTED:
            logger.info("Mission started")
            return True
        else:
            logger.error("Starting mission failed")
            return False