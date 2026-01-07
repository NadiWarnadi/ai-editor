@echo off
echo ====================================
echo AI Video Editor - Windows Setup
echo ====================================

echo Creating virtual environment...
python -m venv venv

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo Installing Python dependencies...
pip install --upgrade pip
pip install -r backend\requirements.txt

echo Creating necessary directories...
mkdir uploads 2>nul
mkdir processed 2>nul

echo.
echo ====================================
echo Setup Complete!
echo ====================================
echo.
echo To start the backend server, run:
echo   call venv\Scripts\activate.bat
echo   uvicorn backend.app.main:app --reload
echo.
echo Then open your browser to:
echo   http://localhost:8000
echo.
pause