@echo off
echo Starting Text-to-3D Architecture Design App...
echo ===============================================

:: Check if virtual environment exists
if not exist "venv\Scripts\activate.bat" (
    echo Error: Virtual environment not found. Please run setup.bat first.
    pause
    exit /b 1
)

:: Check if Node.js dependencies are installed
if not exist "frontend\node_modules" (
    echo Error: Node.js dependencies not found. Please run setup.bat first.
    pause
    exit /b 1
)

echo [1/2] Starting backend server...
start "Backend Server" cmd /k "venv\Scripts\activate.bat && uvicorn backend.app:app --host 0.0.0.0 --port 8000 --reload"

:: Wait a moment for backend to start
timeout /t 3 /nobreak >nul

echo [2/2] Starting frontend server...
start "Frontend Server" cmd /k "cd frontend && npm run dev"

echo.
echo ===============================================
echo Both servers are starting...
echo ===============================================
echo.
echo Please wait a moment for the servers to fully start.
echo.
echo Access the app at:
echo   - Frontend: http://localhost:3000
echo   - Backend API: http://localhost:8000
echo   - API Docs: http://localhost:8000/docs
echo.
echo To stop the servers, close both command windows.
echo.
pause
