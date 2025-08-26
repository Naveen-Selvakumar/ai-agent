@echo off
echo ====================================
echo Code Mentor Agent - Complete Setup
echo ====================================
echo.

REM Check if we're in the right directory
if not exist "backend" (
    echo Error: Please run this script from the code-mentor-extension directory
    echo Make sure you have both 'backend' and 'extension' folders
    pause
    exit /b 1
)

REM Check Python installation
echo [1/6] Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://python.org and try again
    pause
    exit /b 1
)
echo ✅ Python is installed

REM Setup backend
echo.
echo [2/6] Setting up Python backend...
cd backend

REM Create virtual environment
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
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing Python dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo Error: Failed to install dependencies
    pause
    exit /b 1
)
echo ✅ Backend dependencies installed

REM Setup environment file
echo.
echo [3/6] Setting up environment configuration...
if not exist ".env" (
    copy .env.example .env
    echo ✅ Created .env file from template
    echo.
    echo ⚠️  IMPORTANT: You need to edit .env and set your OPENAI_API_KEY
    echo    1. Get your API key from https://platform.openai.com/api-keys
    echo    2. Open backend\.env in a text editor
    echo    3. Replace 'your_openai_api_key_here' with your actual API key
    echo.
    set /p "continue=Press Enter when you've set your API key, or 's' to skip: "
    if /i "%continue%"=="s" (
        echo ⚠️  Skipped API key setup - you'll need to set it later
    )
) else (
    echo ✅ .env file already exists
)

REM Test backend
echo.
echo [4/6] Testing backend setup...
echo Starting server for testing...
start /b python main.py
timeout /t 5 /nobreak >nul

REM Test API connection
python test_api.py
set test_result=%errorlevel%

REM Stop the test server
taskkill /f /im python.exe >nul 2>&1

if %test_result% equ 0 (
    echo ✅ Backend tests passed
) else (
    echo ⚠️  Backend tests failed - check your OpenAI API key
)

cd ..

REM Check Chrome installation
echo.
echo [5/6] Checking Chrome installation...
reg query "HKEY_LOCAL_MACHINE\SOFTWARE\Google\Chrome" >nul 2>&1
if errorlevel 1 (
    reg query "HKEY_LOCAL_MACHINE\SOFTWARE\WOW6432Node\Google\Chrome" >nul 2>&1
    if errorlevel 1 (
        echo ⚠️  Chrome not found in registry - make sure Chrome is installed
    ) else (
        echo ✅ Chrome is installed
    )
) else (
    echo ✅ Chrome is installed
)

REM Extension setup instructions
echo.
echo [6/6] Chrome Extension Setup Instructions:
echo =====================================
echo 1. Open Chrome and go to chrome://extensions/
echo 2. Enable "Developer mode" (toggle in top right)
echo 3. Click "Load unpacked"
echo 4. Select the 'extension' folder in this directory:
echo    %cd%\extension
echo 5. The extension should now appear in your Chrome toolbar
echo.
echo Testing Instructions:
echo 1. Navigate to any LeetCode problem (e.g., leetcode.com/problems/two-sum/)
echo 2. Click the Code Mentor extension icon
echo 3. Try getting hints and analyzing the problem
echo.

REM Create desktop shortcuts
echo Creating shortcuts...
echo @echo off > start_backend.bat
echo cd /d "%cd%\backend" >> start_backend.bat
echo call venv\Scripts\activate.bat >> start_backend.bat
echo python main.py >> start_backend.bat
echo pause >> start_backend.bat

echo ✅ Created start_backend.bat for easy server startup
echo.

echo ====================================
echo 🎉 Setup Complete!
echo ====================================
echo.
echo Quick Start:
echo 1. Run 'start_backend.bat' to start the server
echo 2. Load the extension in Chrome (see instructions above)  
echo 3. Go to LeetCode and start coding with AI assistance!
echo.
echo Need help? Check the README.md file or run the test script
echo.
pause
