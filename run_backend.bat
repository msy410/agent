@echo off
title Backend-FastAPI

set CONDA_ENV=base
set CONDA_ROOT=

if exist "%USERPROFILE%\anaconda3\Scripts\activate.bat" set CONDA_ROOT=%USERPROFILE%\anaconda3
if exist "%USERPROFILE%\miniconda3\Scripts\activate.bat" set CONDA_ROOT=%USERPROFILE%\miniconda3
if exist "C:\ProgramData\Anaconda3\Scripts\activate.bat" set CONDA_ROOT=C:\ProgramData\Anaconda3
if exist "C:\ProgramData\miniconda3\Scripts\activate.bat" set CONDA_ROOT=C:\ProgramData\miniconda3
if exist "C:\Anaconda3\Scripts\activate.bat" set CONDA_ROOT=C:\Anaconda3

if "%CONDA_ROOT%"=="" (
    echo Could not find Anaconda/Miniconda install folder in common locations.
    echo Edit run_backend.bat and set CONDA_ROOT manually.
    pause
    exit /b 1
)

call "%CONDA_ROOT%\Scripts\activate.bat" %CONDA_ENV%

cd /d "%~dp0backend"

python -c "import fastapi" 2>nul
if errorlevel 1 (
    echo fastapi not found in env %CONDA_ENV%, installing dependencies...
    pip install -r requirements.txt
)

echo Launching backend on http://localhost:8000 ...
python main.py
