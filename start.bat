@echo off
title Algorithm Learning System - Launcher

echo Starting backend (http://localhost:8000) ...
start "Backend-FastAPI" cmd /k "%~dp0run_backend.bat"

echo Starting frontend (http://localhost:5173) ...
start "Frontend-Vue" cmd /k "%~dp0run_frontend.bat"

set FRONTEND_URL=http://localhost:5173
set /a WAITCOUNT=0

:waitloop
set /a WAITCOUNT+=1
echo Waiting for frontend to be ready... attempt %WAITCOUNT%/30
timeout /t 1 /nobreak >nul
powershell -NoProfile -Command "try { $c = New-Object Net.Sockets.TcpClient; $c.Connect('localhost',5173); $c.Close(); exit 0 } catch { exit 1 }" >nul 2>&1
if not errorlevel 1 goto opened
if %WAITCOUNT% lss 30 goto waitloop

echo Frontend did not respond within 30 seconds.
echo Check the Frontend-Vue window for errors or the actual port it printed.
goto end

:opened
echo Frontend is up, opening browser ...
start "" %FRONTEND_URL%

:end
echo.
echo Two windows opened:
echo   - Backend window: FastAPI, port 8000
echo   - Frontend window: Vue, port usually 5173
echo.
echo If the browser did not open or shows a blank page, check the
echo Frontend-Vue window output for the actual address/port and open it manually.
echo If the Backend-FastAPI window shows an error, read it and report it back.
echo Close the corresponding window to stop that service.
echo.
pause
