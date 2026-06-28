@echo off
title Frontend-Vue

cd /d "%~dp0frontend"

if not exist node_modules (
    echo Frontend dependencies not found, running npm install ...
    call npm install
) else if not exist node_modules\markmap-view (
    echo New dependencies detected, running npm install ...
    call npm install
)

echo Launching frontend dev server ...
npm run dev
