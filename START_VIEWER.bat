@echo off
echo ===================================================
echo   LD19 LiDAR UDP Viewer
echo ===================================================
echo.

REM Check Python
py -3 --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python 3 not found!
    pause
    exit /b
)

echo Installing dependencies...
py -3 -m pip install pyqtgraph PyQt6 numpy --quiet

echo.
echo Starting LiDAR viewer on UDP port 9999...
echo.
py -3 lidar_viz.py

pause
