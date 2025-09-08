@echo off
echo Text-to-3D Architecture Design App - Windows Setup
echo =====================================================

:: Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python not found. Please install Python 3.10 or later.
    echo Download from: https://www.python.org/downloads/
    pause
    exit /b 1
)

:: Check if Node.js is installed
node --version >nul 2>&1
if errorlevel 1 (
    echo Error: Node.js not found. Please install Node.js 18 or later.
    echo Download from: https://nodejs.org/
    pause
    exit /b 1
)

echo [1/6] Creating Python virtual environment...
python -m venv venv
if errorlevel 1 (
    echo Error: Failed to create virtual environment
    pause
    exit /b 1
)

echo [2/6] Activating virtual environment...
call venv\Scripts\activate.bat

echo [3/6] Installing Python dependencies...
pip install --upgrade pip
pip install -r requirements.txt
if errorlevel 1 (
    echo Error: Failed to install Python dependencies
    pause
    exit /b 1
)

echo [4/6] Initializing database...
python db\init_db.py
if errorlevel 1 (
    echo Error: Failed to initialize database
    pause
    exit /b 1
)

echo [5/6] Installing Node.js dependencies...
cd frontend
npm install
if errorlevel 1 (
    echo Error: Failed to install Node.js dependencies
    pause
    exit /b 1
)
cd ..

echo [6/6] Creating directories...
if not exist "generated_models" mkdir generated_models
if not exist "static" mkdir static
if not exist "logs" mkdir logs

echo.
echo =====================================================
echo Setup completed successfully!
echo =====================================================
echo.
echo To start the development servers:
echo   1. Run: start_dev.bat
echo   OR
echo   2. Manually start:
echo      - Backend: venv\Scripts\activate.bat ^&^& uvicorn backend.app:app --reload
echo      - Frontend: cd frontend ^&^& npm run dev
echo.
echo Access the app at:
echo   - Frontend: http://localhost:3000
echo   - Backend API: http://localhost:8000
echo.
pause
