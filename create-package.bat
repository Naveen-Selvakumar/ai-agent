@echo off
echo Creating deployment package for Code Mentor Extension...
echo.

REM Create build directory
if exist "build" rmdir /s /q build
mkdir build

echo [1/4] Copying extension files...
xcopy "extension" "build\extension\" /E /I /Y
if errorlevel 1 (
    echo Error copying extension files
    pause
    exit /b 1
)

echo [2/4] Copying backend files...
mkdir "build\backend"
copy "backend\*.py" "build\backend\" >nul
copy "backend\requirements.txt" "build\backend\" >nul
copy "backend\.env.example" "build\backend\" >nul
copy "backend\start.bat" "build\backend\" >nul
copy "backend\start.sh" "build\backend\" >nul
copy "backend\README.md" "build\backend\" >nul

echo [3/4] Copying documentation...
copy "README.md" "build\" >nul
copy "LICENSE" "build\" >nul
copy "TROUBLESHOOTING.md" "build\" >nul
copy "DEVELOPMENT.md" "build\" >nul
copy "package.json" "build\" >nul
copy "setup.bat" "build\" >nul
copy "setup.sh" "build\" >nul

echo [4/4] Creating ZIP file...
REM Use PowerShell to create ZIP file
powershell -command "Compress-Archive -Path 'build\*' -DestinationPath 'code-mentor-extension.zip' -Force"

if exist "code-mentor-extension.zip" (
    echo ✅ Successfully created code-mentor-extension.zip
    
    REM Get file size
    for %%I in (code-mentor-extension.zip) do set size=%%~zI
    set /a size_mb=%size%/1024/1024
    echo 📦 Package size: %size_mb% MB
    
    echo.
    echo Package contents:
    echo - extension/     (Chrome Extension files)
    echo - backend/       (Python FastAPI backend)
    echo - Documentation and setup scripts
    echo.
    echo Ready for distribution! 🚀
) else (
    echo ❌ Failed to create ZIP file
    echo Please check if PowerShell is available
)

echo.
pause
