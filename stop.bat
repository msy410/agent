@echo off
title Algorithm Learning System - Stop

echo Stopping processes on port 8000 (backend) and 5173 (frontend) ...

for /f "tokens=5" %%p in ('netstat -aon ^| findstr ":8000" ^| findstr "LISTENING"') do (
    echo Killing backend PID %%p
    taskkill /F /PID %%p >nul 2>&1
)

for /f "tokens=5" %%p in ('netstat -aon ^| findstr ":5173" ^| findstr "LISTENING"') do (
    echo Killing frontend PID %%p
    taskkill /F /PID %%p >nul 2>&1
)

echo Done.
pause
