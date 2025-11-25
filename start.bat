@echo off
chcp 65001 >nul 2>&1
title WebSocket Server Launcher

echo.
echo WebSocket Server Smart Launcher
echo ====================================
echo.

REM Check virtual environment
if not exist ".venv\Scripts\python.exe" (
    echo ERROR: Virtual environment not found!
    echo Please run: python -m venv .venv
    pause
    exit /b 1
)

echo OK: Virtual environment check passed
echo.

REM Check server file
if not exist "server.py" (
    echo ERROR: Server file not found: server.py
    pause
    exit /b 1
)

echo OK: Server file check passed
echo.

REM Check port usage
echo Checking port 8765 usage...
netstat -ano | findstr :8765 >nul
if %errorlevel% neq 0 (
    echo OK: Port 8765 is available
) else (
    echo WARN: Port 8765 is in use, finding and terminating processes...

    REM Find and terminate processes using the port
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr :8765') do (
        echo Terminating process PID: %%a
        taskkill /PID %%a /F >nul 2>&1
    )

    REM Wait for port to be released
    echo Waiting for port to be released...
    timeout /t 2 /nobreak >nul

    REM Check again
    netstat -ano | findstr :8765 >nul
    if %errorlevel% neq 0 (
        echo OK: Port 8765 is now free
    ) else (
        echo WARN: Port is still in use, please handle manually
        pause
        exit /b 1
    )
)

echo.
echo Starting WebSocket server...
echo Address: ws://localhost:8765
echo Info: ws://localhost:8765/info
echo Press Ctrl+C to stop server
echo.
echo ====================================
echo.

REM Activate virtual environment and start server
call .venv\Scripts\activate.bat
python server.py

echo.
echo Server stopped
pause