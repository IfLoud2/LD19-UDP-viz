"""
UDP Test Script
================
Simple console listener to verify UDP packets are arriving.

Usage:
    python udp_test.py [port]
"""
import socket
import sys

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 9999

print(f"Listening on UDP port {PORT}...")
print("Press Ctrl+C to stop\n")

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
sock.bind(('0.0.0.0', PORT))

try:
    while True:
        data, addr = sock.recvfrom(65535)
        preview = data[:120].decode('utf-8', errors='replace')
        preview = preview.replace('\n', '\\n').replace('\r', '\\r')
        print(f"[{addr[0]}:{addr[1]}] {len(data)} bytes: {preview}")
except KeyboardInterrupt:
    print("\nStopped.")
finally:
    sock.close()
