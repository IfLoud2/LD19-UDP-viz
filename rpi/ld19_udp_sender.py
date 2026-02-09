#!/usr/bin/env python3
"""
LD19 LiDAR to UDP Bridge - Raspberry Pi
========================================
Reads LD19 native packets from UART and sends to PC via UDP.

Hardware:
    LD19 TX → RPi GPIO15 (RXD / Pin 10)
    LD19 GND → RPi GND
    LD19 VCC → 5V

Usage:
    python3 ld19_udp_sender.py --target 192.168.50.114

Enable UART first:
    sudo raspi-config → Interface Options → Serial Port
    - Login shell: NO
    - Hardware enabled: YES
    sudo reboot
"""
import serial
import socket
import struct
import time
import argparse

# =============================================================================
# CONFIGURATION
# =============================================================================
UART_PORT = '/dev/serial0'
UART_BAUD = 230400

TARGET_IP = '192.168.50.114'  # Your PC IP
TARGET_PORT = 9999

# LD19 Protocol
LD19_HEADER = bytes([0x54, 0x2C])
LD19_PACKET_SIZE = 47

# =============================================================================
# CRC8 Table for LD19
# =============================================================================
CRC_TABLE = [
    0x00, 0x4d, 0x9a, 0xd7, 0x79, 0x34, 0xe3, 0xae,
    0xf2, 0xbf, 0x68, 0x25, 0x8b, 0xc6, 0x11, 0x5c,
    0xa9, 0xe4, 0x33, 0x7e, 0xd0, 0x9d, 0x4a, 0x07,
    0x5b, 0x16, 0xc1, 0x8c, 0x22, 0x6f, 0xb8, 0xf5,
    0x1f, 0x52, 0x85, 0xc8, 0x66, 0x2b, 0xfc, 0xb1,
    0xed, 0xa0, 0x77, 0x3a, 0x94, 0xd9, 0x0e, 0x43,
    0xb6, 0xfb, 0x2c, 0x61, 0xcf, 0x82, 0x55, 0x18,
    0x44, 0x09, 0xde, 0x93, 0x3d, 0x70, 0xa7, 0xea,
    0x3e, 0x73, 0xa4, 0xe9, 0x47, 0x0a, 0xdd, 0x90,
    0xcc, 0x81, 0x56, 0x1b, 0xb5, 0xf8, 0x2f, 0x62,
    0x97, 0xda, 0x0d, 0x40, 0xee, 0xa3, 0x74, 0x39,
    0x65, 0x28, 0xff, 0xb2, 0x1c, 0x51, 0x86, 0xcb,
    0x21, 0x6c, 0xbb, 0xf6, 0x58, 0x15, 0xc2, 0x8f,
    0xd3, 0x9e, 0x49, 0x04, 0xaa, 0xe7, 0x30, 0x7d,
    0x88, 0xc5, 0x12, 0x5f, 0xf1, 0xbc, 0x6b, 0x26,
    0x7a, 0x37, 0xe0, 0xad, 0x03, 0x4e, 0x99, 0xd4,
    0x7c, 0x31, 0xe6, 0xab, 0x05, 0x48, 0x9f, 0xd2,
    0x8e, 0xc3, 0x14, 0x59, 0xf7, 0xba, 0x6d, 0x20,
    0xd5, 0x98, 0x4f, 0x02, 0xac, 0xe1, 0x36, 0x7b,
    0x27, 0x6a, 0xbd, 0xf0, 0x5e, 0x13, 0xc4, 0x89,
    0x63, 0x2e, 0xf9, 0xb4, 0x1a, 0x57, 0x80, 0xcd,
    0x91, 0xdc, 0x0b, 0x46, 0xe8, 0xa5, 0x72, 0x3f,
    0xca, 0x87, 0x50, 0x1d, 0xb3, 0xfe, 0x29, 0x64,
    0x38, 0x75, 0xa2, 0xef, 0x41, 0x0c, 0xdb, 0x96,
    0x42, 0x0f, 0xd8, 0x95, 0x3b, 0x76, 0xa1, 0xec,
    0xb0, 0xfd, 0x2a, 0x67, 0xc9, 0x84, 0x53, 0x1e,
    0xeb, 0xa6, 0x71, 0x3c, 0x92, 0xdf, 0x08, 0x45,
    0x19, 0x54, 0x83, 0xce, 0x60, 0x2d, 0xfa, 0xb7,
    0x5d, 0x10, 0xc7, 0x8a, 0x24, 0x69, 0xbe, 0xf3,
    0xaf, 0xe2, 0x35, 0x78, 0xd6, 0x9b, 0x4c, 0x01,
    0xf4, 0xb9, 0x6e, 0x23, 0x8d, 0xc0, 0x17, 0x5a,
    0x06, 0x4b, 0x9c, 0xd1, 0x7f, 0x32, 0xe5, 0xa8,
]

def crc8(data):
    crc = 0
    for byte in data:
        crc = CRC_TABLE[(crc ^ byte) & 0xFF]
    return crc

# =============================================================================
# MAIN
# =============================================================================
def main():
    parser = argparse.ArgumentParser(description='LD19 to UDP sender')
    parser.add_argument('--target', default=TARGET_IP, help='PC IP address')
    parser.add_argument('--port', type=int, default=TARGET_PORT, help='UDP port')
    parser.add_argument('--uart', default=UART_PORT, help='UART device')
    args = parser.parse_args()
    
    print("="*50)
    print("  LD19 LiDAR → UDP Sender")
    print("="*50)
    print(f"  UART: {args.uart} @ {UART_BAUD}")
    print(f"  Target: {args.target}:{args.port}")
    print("="*50)
    
    # Open UART
    try:
        ser = serial.Serial(args.uart, UART_BAUD, timeout=0.1)
        print(f"[UART] Opened {args.uart}")
    except Exception as e:
        print(f"[ERROR] Cannot open UART: {e}")
        print("  Run: sudo raspi-config → Interface Options → Serial")
        return
    
    # Create UDP socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    print(f"[UDP] Ready to send to {args.target}:{args.port}")
    
    buffer = bytearray()
    packets_sent = 0
    points_sent = 0
    last_stats = time.time()
    
    print("[RUNNING] Press Ctrl+C to stop\n")
    
    try:
        while True:
            # Read from UART
            if ser.in_waiting > 0:
                data = ser.read(ser.in_waiting)
                buffer.extend(data)
            
            # Prevent overflow
            if len(buffer) > 4096:
                buffer = buffer[-2048:]
            
            # Parse packets
            while len(buffer) >= LD19_PACKET_SIZE:
                # Find header
                idx = -1
                for i in range(len(buffer) - 1):
                    if buffer[i] == 0x54 and buffer[i+1] == 0x2C:
                        idx = i
                        break
                
                if idx == -1:
                    buffer = buffer[-1:]
                    break
                
                if idx > 0:
                    buffer = buffer[idx:]
                
                if len(buffer) < LD19_PACKET_SIZE:
                    break
                
                packet = bytes(buffer[:LD19_PACKET_SIZE])
                
                # Verify CRC
                if crc8(packet[0:46]) != packet[46]:
                    buffer = buffer[2:]
                    continue
                
                # Parse packet
                start_angle = struct.unpack_from('<H', packet, 4)[0] / 100.0
                end_angle = struct.unpack_from('<H', packet, 42)[0] / 100.0
                
                if end_angle < start_angle:
                    end_angle += 360.0
                
                angle_step = (end_angle - start_angle) / 11.0 if end_angle != start_angle else 0
                
                # Build CSV lines
                lines = []
                for i in range(12):
                    offset = 6 + i * 3
                    dist_mm = struct.unpack_from('<H', packet, offset)[0]
                    intensity = packet[offset + 2]
                    
                    if dist_mm > 0:
                        angle_deg = (start_angle + i * angle_step) % 360.0
                        lines.append(f"{angle_deg:.2f},{dist_mm},{intensity}\n")
                        points_sent += 1
                
                # Send UDP
                if lines:
                    payload = ''.join(lines).encode('utf-8')
                    sock.sendto(payload, (args.target, args.port))
                    packets_sent += 1
                
                buffer = buffer[LD19_PACKET_SIZE:]
            
            # Stats every 5 seconds
            now = time.time()
            if now - last_stats >= 5.0:
                print(f"[STATS] Packets: {packets_sent}, Points: {points_sent}")
                last_stats = now
            
            time.sleep(0.001)
            
    except KeyboardInterrupt:
        print("\n[STOPPED]")
    finally:
        ser.close()
        sock.close()

if __name__ == '__main__':
    main()
