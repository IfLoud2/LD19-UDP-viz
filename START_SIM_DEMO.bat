@echo off
echo ===================================================
echo   LiDAR UDP Simulation Demo
echo   1. Starts the Viewer
echo   2. Starts the Data Simulator
echo ===================================================
echo.

start "LiDAR Viewer" cmd /c "python lidar_viz.py"

echo Waiting for viewer to start...
timeout /t 2 >nul

echo Starting Simulator...
python udp_sim.py

pause
