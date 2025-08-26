#!/bin/bash

echo "===================================="
echo "Code Mentor Agent - Complete Setup"
echo "===================================="
echo

# Check if we're in the right directory
if [ ! -d "backend" ] || [ ! -d "extension" ]; then
    echo "Error: Please run this script from the code-mentor-extension directory"
    echo "Make sure you have both 'backend' and 'extension' folders"
    exit 1
fi

# Check Python installation
echo "[1/6] Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    echo "Please install Python 3.8+ and try again"
    exit 1
fi
echo "✅ Python is installed"

# Setup backend
echo
echo "[2/6] Setting up Python backend..."
cd backend

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "Error: Failed to create virtual environment"
        exit 1
    fi
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "Installing Python dependencies..."
pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "Error: Failed to install dependencies"
    exit 1
fi
echo "✅ Backend dependencies installed"

# Setup environment file
echo
echo "[3/6] Setting up environment configuration..."
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "✅ Created .env file from template"
    echo
    echo "⚠️  IMPORTANT: You need to edit .env and set your OPENAI_API_KEY"
    echo "   1. Get your API key from https://platform.openai.com/api-keys"
    echo "   2. Open backend/.env in a text editor"
    echo "   3. Replace 'your_openai_api_key_here' with your actual API key"
    echo
    read -p "Press Enter when you've set your API key, or 's' to skip: " continue
    if [ "$continue" = "s" ] || [ "$continue" = "S" ]; then
        echo "⚠️  Skipped API key setup - you'll need to set it later"
    fi
else
    echo "✅ .env file already exists"
fi

# Test backend
echo
echo "[4/6] Testing backend setup..."
echo "Starting server for testing..."
python main.py &
SERVER_PID=$!
sleep 5

# Test API connection
python test_api.py
test_result=$?

# Stop the test server
kill $SERVER_PID 2>/dev/null

if [ $test_result -eq 0 ]; then
    echo "✅ Backend tests passed"
else
    echo "⚠️  Backend tests failed - check your OpenAI API key"
fi

cd ..

# Check Chrome installation (basic check)
echo
echo "[5/6] Checking for Chrome browser..."
if command -v google-chrome &> /dev/null || command -v chromium-browser &> /dev/null || command -v chrome &> /dev/null; then
    echo "✅ Chrome/Chromium browser found"
elif [ -d "/Applications/Google Chrome.app" ]; then
    echo "✅ Chrome found (macOS)"
else
    echo "⚠️  Chrome browser not found - make sure Chrome is installed"
fi

# Extension setup instructions
echo
echo "[6/6] Chrome Extension Setup Instructions:"
echo "========================================="
echo "1. Open Chrome and go to chrome://extensions/"
echo "2. Enable 'Developer mode' (toggle in top right)"
echo "3. Click 'Load unpacked'"
echo "4. Select the 'extension' folder in this directory:"
echo "   $(pwd)/extension"
echo "5. The extension should now appear in your Chrome toolbar"
echo
echo "Testing Instructions:"
echo "1. Navigate to any LeetCode problem (e.g., leetcode.com/problems/two-sum/)"
echo "2. Click the Code Mentor extension icon"
echo "3. Try getting hints and analyzing the problem"
echo

# Create startup script
echo "Creating startup script..."
cat > start_backend.sh << 'EOF'
#!/bin/bash
cd "$(dirname "$0")/backend"
source venv/bin/activate
python main.py
EOF

chmod +x start_backend.sh
echo "✅ Created start_backend.sh for easy server startup"
echo

echo "===================================="
echo "🎉 Setup Complete!"
echo "===================================="
echo
echo "Quick Start:"
echo "1. Run './start_backend.sh' to start the server"
echo "2. Load the extension in Chrome (see instructions above)"
echo "3. Go to LeetCode and start coding with AI assistance!"
echo
echo "Need help? Check the README.md file or run the test script"
echo
