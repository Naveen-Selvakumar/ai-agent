@echo off
echo Starting Code Mentor Agent Backend...
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python 3.8+ and try again
    pause
    exit /b 1
)

REM Check if virtual environment exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo Error: Failed to create virtual environment
        pause
        exit /b 1
    )
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Check if requirements are installed
pip list | findstr "fastapi" >nul
if errorlevel 1 (
    echo Installing dependencies...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo Error: Failed to install dependencies
        pause
        exit /b 1
    )
)

REM Check for .env file
if not exist ".env" (
    echo Warning: .env file not found
    echo Please copy .env.example to .env and set your OPENAI_API_KEY
    echo.
    if exist ".env.example" (
        copy .env.example .env
        echo Created .env file from template
        echo Please edit .env and set your OPENAI_API_KEY
        pause
    )
)

REM Start the server
echo Starting FastAPI server...
python main.py

REM Keep window open on error
if errorlevel 1 (
    echo.
    echo Error: Server failed to start
    pause
)
