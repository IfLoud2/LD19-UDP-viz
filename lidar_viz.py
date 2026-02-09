"""
LD19 LiDAR Real-Time Visualization
===================================
Receives UDP data from RPi and displays 2D point cloud.

Data format: angle_deg,distance_mm,intensity\n
Example: 284.98,401,224

Usage:
    pip install pyqtgraph PyQt6 numpy
    python lidar_viz.py

Controls:
    - Mouse wheel: Zoom
    - Right-click drag: Pan
    - 'R': Reset view
"""
import socket
import numpy as np
import pyqtgraph as pg
from pyqtgraph.Qt import QtCore, QtWidgets
import math
import sys

# =============================================================================
# CONFIGURATION
# =============================================================================
UDP_HOST = '0.0.0.0'
UDP_PORT = 9999

# Filtering
MIN_DIST_MM = 1
MAX_DIST_MM = 8000

# Display
MAX_POINTS = 2000       # Sliding window size
UPDATE_FPS = 30         # Target refresh rate

# Orientation adjustments
ANGLE_OFFSET_DEG = 0    # Add this to all angles (rotate view)
INVERT_CW = False       # If True: angle = -angle (flip CW/CCW)

# =============================================================================
# VISUALIZATION
# =============================================================================
class LidarViewer:
    def __init__(self):
        # Create application
        self.app = QtWidgets.QApplication(sys.argv)
        
        # Create window
        self.win = pg.GraphicsLayoutWidget(show=True, title="LD19 LiDAR Viewer")
        self.win.resize(1000, 1000)
        self.win.setWindowTitle("LD19 LiDAR - Real-Time")
        
        # Create plot
        self.plot = self.win.addPlot(title="2D Point Cloud (mm)")
        self.plot.setAspectLocked(True)
        self.plot.setLabel('left', 'Y', units='mm')
        self.plot.setLabel('bottom', 'X', units='mm')
        self.plot.showGrid(x=True, y=True, alpha=0.3)
        self.plot.setRange(xRange=[-MAX_DIST_MM, MAX_DIST_MM], 
                           yRange=[-MAX_DIST_MM, MAX_DIST_MM])
        
        # Add crosshair at origin
        self.plot.addLine(x=0, pen=pg.mkPen('g', width=1, style=QtCore.Qt.PenStyle.DashLine))
        self.plot.addLine(y=0, pen=pg.mkPen('g', width=1, style=QtCore.Qt.PenStyle.DashLine))
        
        # Create scatter plot
        self.scatter = pg.ScatterPlotItem(size=3, pen=None, brush=pg.mkBrush(100, 150, 255, 200))
        self.plot.addItem(self.scatter)
        
        # Point buffer (sliding window)
        self.points_x = []
        self.points_y = []
        
        # Stats
        self.packets_received = 0
        self.points_total = 0
        
        # Status text
        self.status = pg.TextItem(text="Waiting for data...", color='w', anchor=(0, 0))
        self.status.setPos(-MAX_DIST_MM * 0.95, MAX_DIST_MM * 0.95)
        self.plot.addItem(self.status)
        
        # UDP socket
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind((UDP_HOST, UDP_PORT))
        self.sock.setblocking(False)
        print(f"[UDP] Listening on {UDP_HOST}:{UDP_PORT}")
        
        # Timer for updates
        self.timer = QtCore.QTimer()
        self.timer.timeout.connect(self.update)
        self.timer.start(int(1000 / UPDATE_FPS))
        
        # Keyboard shortcut for reset
        self.win.keyPressEvent = self.on_key
    
    def on_key(self, event):
        if event.key() == QtCore.Qt.Key.Key_R:
            self.plot.setRange(xRange=[-MAX_DIST_MM, MAX_DIST_MM], 
                               yRange=[-MAX_DIST_MM, MAX_DIST_MM])
    
    def update(self):
        # Read all available UDP packets
        new_points = []
        
        while True:
            try:
                data, addr = self.sock.recvfrom(65535)
                self.packets_received += 1
                
                # Parse lines
                text = data.decode('utf-8', errors='ignore')
                lines = text.strip().split('\n')
                
                for line in lines:
                    line = line.strip()
                    if not line:
                        continue
                    
                    try:
                        parts = line.split(',')
                        if len(parts) >= 2:
                            angle_deg = float(parts[0])
                            dist_mm = float(parts[1])
                            # intensity = int(parts[2]) if len(parts) >= 3 else 0
                            
                            # Filter
                            if dist_mm <= MIN_DIST_MM or dist_mm > MAX_DIST_MM:
                                continue
                            
                            # Apply orientation adjustments
                            angle_deg = angle_deg + ANGLE_OFFSET_DEG
                            if INVERT_CW:
                                angle_deg = -angle_deg
                            
                            # Convert to XY (mm)
                            angle_rad = math.radians(angle_deg)
                            x = dist_mm * math.cos(angle_rad)
                            y = dist_mm * math.sin(angle_rad)
                            
                            new_points.append((x, y))
                            self.points_total += 1
                    except:
                        pass
                        
            except BlockingIOError:
                break
            except Exception as e:
                print(f"[UDP] Error: {e}")
                break
        
        # Add new points to buffer
        if new_points:
            for x, y in new_points:
                self.points_x.append(x)
                self.points_y.append(y)
            
            # Keep only last MAX_POINTS
            if len(self.points_x) > MAX_POINTS:
                self.points_x = self.points_x[-MAX_POINTS:]
                self.points_y = self.points_y[-MAX_POINTS:]
            
            # Update scatter plot
            self.scatter.setData(self.points_x, self.points_y)
            
            # Update status
            self.status.setText(f"Points: {len(self.points_x)} | Total: {self.points_total} | Packets: {self.packets_received}")
    
    def run(self):
        print("="*50)
        print("  LD19 LiDAR Viewer")
        print("="*50)
        print(f"  UDP Port: {UDP_PORT}")
        print(f"  Max Distance: {MAX_DIST_MM} mm")
        print(f"  Angle Offset: {ANGLE_OFFSET_DEG}°")
        print(f"  Invert CW: {INVERT_CW}")
        print("="*50)
        print("  Press 'R' to reset view")
        print("  Mouse wheel to zoom, right-click drag to pan")
        print("="*50)
        sys.exit(self.app.exec())

# =============================================================================
# MAIN
# =============================================================================
if __name__ == '__main__':
    viewer = LidarViewer()
    viewer.run()
