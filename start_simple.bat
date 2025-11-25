@echo off
title WebSocket Server

echo Starting WebSocket Server...

REM Check virtual environment
if not exist ".venv\Scripts\python.exe" (
    echo ERROR: Virtual environment not found!
    echo Please run: python -m venv .venv
    pause
    exit /b 1
)

REM Check server file
if not exist "server.py" (
    echo ERROR: Server file not found!
    pause
    exit /b 1
)

REM Kill processes using port 8765
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :8765 2^>nul') do (
    taskkill /PID %%a /F >nul 2>&1
)

REM Wait a moment
timeout /t 1 /nobreak >nul

echo Starting server on ws://localhost:8765
echo Press Ctrl+C to stop
echo.

call .venv\Scripts\activate.bat
python server.py

pause