@echo off
setlocal
echo === ParcelPilot AI - Windows Python 3.14 setup ===
py -3.14 --version
if errorlevel 1 (
  echo Python 3.14 was not found. Install Python 3.14 first.
  exit /b 1
)

if exist .venv (
  echo Removing existing .venv...
  rmdir /s /q .venv
)

echo Creating Python 3.14 virtual environment...
py -3.14 -m venv .venv
if errorlevel 1 exit /b 1

call .venv\Scripts\activate.bat
python --version
python -m pip install --upgrade pip

echo Installing binary wheels only...
python -m pip install --only-binary=:all: -r requirements-windows-py314.txt
if errorlevel 1 (
  echo.
  echo Dependency installation failed without source builds.
  echo This means a compatible Windows wheel is unavailable for your Python architecture.
  echo No Visual Studio or Rust build should be required.
  exit /b 1
)

echo.
echo === Installation complete ===
python scripts\check_runtime.py
