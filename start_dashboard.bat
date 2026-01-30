@echo off
setlocal
title MT5 Dashboard Launcher
color 0b

echo ===================================================
echo   MT5 Algo Dashboard - Professional Launcher
echo ===================================================

:: 1. PORT CLEANUP (Safe & Precise)
echo [*] Releasing old ports (6969, 6968)...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr /R /C:":6969 *LISTENING"') do (
    taskkill /F /PID %%a /T >nul 2>&1
)
for /f "tokens=5" %%a in ('netstat -ano ^| findstr /R /C:":6968 *LISTENING"') do (
    taskkill /F /PID %%a /T >nul 2>&1
)

:: 2. LAUNCH BACKEND (Port 6969)
echo [*] Starting Backend Server (Port 6969)...
start "MT5_BACKEND_6969" cmd /k "python -m uvicorn app.main:app --host 127.0.0.1 --port 6969 --reload"

:: 3. LAUNCH FRONTEND (Port 6968)
echo [*] Starting Frontend Client (Port 6968)...
cd frontend
start "MT5_FRONTEND_6968" cmd /k "bun run dev --port 6968"
cd ..

:: 4. WAIT AND BROWSER
echo [*] Initializing UI...
timeout /t 5 /nobreak >nul
start http://localhost:6968

echo.
echo ===================================================
echo   STATUS: Full stack session initiated.
echo   Backend: http://localhost:6969
echo   Frontend: http://localhost:6968
echo ===================================================
timeout /t 5 >nul
exit
