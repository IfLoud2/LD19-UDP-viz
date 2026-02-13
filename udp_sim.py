"""
LiDAR UDP Simulator
===================
Generates synthetic LiDAR data (rectangular room + moving obstacle) and streams via UDP to localhost:9999.

Usage:
    python udp_sim.py
"""
import socket
import math
import time
import random

# Configuration
TARGET_IP = '127.0.0.1'
TARGET_PORT = 9999
SCAN_RATE_HZ = 10
POINTS_PER_SCAN = 360

# Room dimensions (mm) centered at (0,0)
ROOM_WIDTH = 4000
ROOM_HEIGHT = 3000

# Moving obstacle
OBSTACLE_RADIUS = 300
obstacle_angle = 0.0

def ray_intersect_rect(ray_angle_rad, width, height):
    """Calculate distance to rectangular boundary."""
    # Normalize angle to -pi to pi
    ray_angle_rad = (ray_angle_rad + math.pi) % (2 * math.pi) - math.pi
    
    # Avoid division by zero
    cos_a = math.cos(ray_angle_rad)
    sin_a = math.sin(ray_angle_rad)
    
    if abs(cos_a) < 1e-6: cos_a = 1e-6
    if abs(sin_a) < 1e-6: sin_a = 1e-6
    
    # Distance to vertical walls (x = +/- width/2)
    dist_x = (width / 2) / abs(cos_a)
    
    # Distance to horizontal walls (y = +/- height/2)
    dist_y = (height / 2) / abs(sin_a)
    
    return min(dist_x, dist_y)

def main():
    global obstacle_angle
    
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    print(f"Simulating LiDAR data on UDP {TARGET_IP}:{TARGET_PORT}...")
    print("Press Ctrl+C to stop")
    
    try:
        while True:
            lines = []
            
            # Update moving obstacle position (orbiting)
            obs_x = 1500 * math.cos(obstacle_angle)
            obs_y = 1000 * math.sin(obstacle_angle)
            obstacle_angle += 0.05
            
            for i in range(POINTS_PER_SCAN):
                angle_deg = (i * (360.0 / POINTS_PER_SCAN)) % 360.0
                angle_rad = math.radians(angle_deg)
                
                # 1. Room distance
                dist = ray_intersect_rect(angle_rad, ROOM_WIDTH, ROOM_HEIGHT)
                
                # 2. Check collision with obstacle (circle)
                # Simple check: distance from ray to circle center
                # Vector to circle center
                dx = obs_x
                dy = obs_y
                # Project onto ray direction
                proj = dx * math.cos(angle_rad) + dy * math.sin(angle_rad)
                
                # If projection is positive (in front)
                if proj > 0:
                    # Perpendicular distance to ray
                    perp_dist = math.sqrt(dx*dx + dy*dy - proj*proj)
                    if perp_dist < OBSTACLE_RADIUS:
                        # Intersection distance (approx)
                        intersect_dist = proj - math.sqrt(OBSTACLE_RADIUS**2 - perp_dist**2)
                        if intersect_dist > 0 and intersect_dist < dist:
                            dist = intersect_dist
                
                # Add noise
                dist += random.uniform(-10, 10)
                
                intensity = 200
                lines.append(f"{angle_deg:.2f},{dist:.1f},{intensity}\n")
            
            # Send packets (split into chunks like real packets)
            chunk_size = 12
            for i in range(0, len(lines), chunk_size):
                payload = ''.join(lines[i:i+chunk_size]).encode('utf-8')
                sock.sendto(payload, (TARGET_IP, TARGET_PORT))
            
            time.sleep(1.0 / SCAN_RATE_HZ)
            
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        sock.close()

if __name__ == '__main__':
    main()
