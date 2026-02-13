# LD19 UDP Visualization

Real-time 2D Lidar visualization system using a Raspberry Pi Zero 2W as a WiFi bridge and a Windows PC for display.

## 🎯 Purpose / But du projet

The goal is to visualize Lidar data wirelessly on a PC without a direct USB connection.
Le but est de visualiser les données du Lidar sans fil sur un PC, sans connexion USB directe.

- **Sensor**: LDROBOT LD19 (UART)
- **Bridge**: Raspberry Pi Zero 2W (UART → UDP)
- **Client**: Windows PC (UDP → PyQtGraph Visualization)

## 🏗️ Architecture

```mermaid
graph LR
    L["LD19 LiDAR"] -->|"UART (Tx/Rx)"| R["Raspberry Pi Zero 2W"]
    R -->|"UDP Stream (Port 9999)"| P["PC Windows"]
    P -->|"Python PyQtGraph"| V["Visualization Window"]
    
    subgraph RPi Logic
        U["UART Reader"] --> P1["Parser (0x54 0x2C)"]
        P1 --> F["Filter & Format"]
        F --> N["Network Sender"]
    end
    
    subgraph PC Logic
        S["UDP Listener"] --> Q["Data Queue"]
        Q --> G["PyQtGraph Plot"]
    end
```

### Data Flow / Flux de données

1. **LD19**: Sends raw bytes (47-byte packets) at 230400 baud.
2. **RPi (`ld19_udp_sender.py`)**: 
   - Reads packets from `/dev/serial0`.
   - Validates CRC.
   - Converts polar coordinates (angle, distance) to string format.
   - Sends UDP packets to PC IP.
   - Format: `angle,distance,intensity\n` (e.g., `120.5,1500,200\n`).
3. **PC (`lidar_viz.py`)**:
   - Listens on UDP port 9999.
   - Parses incoming CSV strings.
   - Converts Polar to Cartesian (X,Y) coordinates.
   - Updates a high-performance ScatterPlot (PyQtGraph) at 30 FPS.

---

## 🚀 Getting Started / Mise en marche

### 1. Raspberry Pi Setup (Sender)

**Hardware:**
- **RX (GPIO 15 / Pin 10)** → LD19 TX (Yellow)
- **5V (Pin 2)** → LD19 VCC (Red)
- **GND (Pin 6)** → LD19 GND (Black)

**Software:**
1. Enable Serial Port in `raspi-config` (Interface Options > Serial Port > Login Shell: NO, Hardware: YES).
2. Copy `rpi/ld19_udp_sender.py` to the Pi.
3. Run the sender (replace with your PC's IP):
   ```bash
   python3 ld19_udp_sender.py --target 192.168.50.114
   ```

### 2. PC Setup (Viewer)

**Prerequisites:**
- Python 3.x
- Allow UDP Port 9999 in Windows Firewall (Admin PowerShell):
  ```powershell
  New-NetFirewallRule -DisplayName "LiDAR UDP 9999" -Direction Inbound -Protocol UDP -LocalPort 9999 -Action Allow
  ```

**Running:**
1. Clone this repo.
2. Run the launcher (installs dependencies automatically):
   ```cmd
   START_VIEWER.bat
   ```
   Or manually:
   ```cmd
   pip install pyqtgraph PyQt6 numpy
   python lidar_viz.py
   ```

## 🎮 Simulation Mode (Demo)

If you don't have the hardware yet, you can run a simulation:

1. **Launch Demo**:
   ```cmd
   START_SIM_DEMO.bat
   ```
   This starts the viewer and a simulator script (`udp_sim.py`) that generates fake LiDAR data (rectangular room + moving obstacle).

2. **Manual Run**:
   - Terminal 1: `python lidar_viz.py`
   - Terminal 2: `python udp_sim.py`
