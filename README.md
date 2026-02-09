# LD19 LiDAR UDP Viewer

Real-time 2D visualization of LD19 LiDAR data streamed via UDP from Raspberry Pi.

## Architecture

```
LD19 LiDAR → RPi (UART) → UDP → PC (lidar_viz.py)
```

## Setup

### 1. Install Dependencies (PC)

```powershell
pip install pyqtgraph PyQt6 numpy
```

### 2. Allow UDP Port in Windows Firewall

Run PowerShell as Administrator:

```powershell
New-NetFirewallRule -DisplayName "LiDAR UDP 9999" -Direction Inbound -Protocol UDP -LocalPort 9999 -Action Allow
```

### 3. Test UDP Reception

First, verify packets are arriving:

```powershell
python udp_test.py
```

You should see output like:
```
[192.168.50.245:12345] 156 bytes: 284.98,401,224\n285.31,405,220\n...
```

### 4. Run Visualization

```powershell
python lidar_viz.py
```

## Configuration

Edit `lidar_viz.py` to change:

| Variable | Default | Description |
|----------|---------|-------------|
| `UDP_PORT` | 9999 | UDP listening port |
| `MAX_DIST_MM` | 8000 | Maximum distance filter |
| `MAX_POINTS` | 2000 | Sliding window size |
| `UPDATE_FPS` | 30 | Display refresh rate |
| `ANGLE_OFFSET_DEG` | 0 | Rotate view (degrees) |
| `INVERT_CW` | False | Flip CW/CCW direction |

## Controls

- **Mouse wheel**: Zoom in/out
- **Right-click drag**: Pan
- **R**: Reset view to default

## Data Format

Each UDP packet contains multiple lines:
```
angle_deg,distance_mm,intensity
284.98,401,224
285.31,405,220
...
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| No packets | Check firewall, verify RPi IP/port |
| Points mirrored | Set `INVERT_CW = True` |
| Points rotated | Adjust `ANGLE_OFFSET_DEG` |
| Laggy display | Reduce `MAX_POINTS` or `UPDATE_FPS` |
