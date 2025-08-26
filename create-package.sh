#!/bin/bash

echo "Creating deployment package for Code Mentor Extension..."
echo

# Create build directory
if [ -d "build" ]; then
    rm -rf build
fi
mkdir build

echo "[1/4] Copying extension files..."
cp -r extension build/
if [ $? -ne 0 ]; then
    echo "Error copying extension files"
    exit 1
fi

echo "[2/4] Copying backend files..."
mkdir build/backend
cp backend/*.py build/backend/
cp backend/requirements.txt build/backend/
cp backend/.env.example build/backend/
cp backend/start.* build/backend/
cp backend/README.md build/backend/

echo "[3/4] Copying documentation..."
cp README.md build/
cp LICENSE build/
cp TROUBLESHOOTING.md build/
cp DEVELOPMENT.md build/
cp package.json build/
cp setup.* build/

echo "[4/4] Creating ZIP file..."
if command -v zip &> /dev/null; then
    cd build
    zip -r ../code-mentor-extension.zip .
    cd ..
elif command -v tar &> /dev/null; then
    tar -czf code-mentor-extension.tar.gz -C build .
    echo "Created code-mentor-extension.tar.gz (zip not available)"
else
    echo "Warning: Neither zip nor tar available, creating directory package only"
fi

if [ -f "code-mentor-extension.zip" ] || [ -f "code-mentor-extension.tar.gz" ]; then
    echo "✅ Successfully created package"
    
    # Get file size
    if [ -f "code-mentor-extension.zip" ]; then
        size=$(wc -c < code-mentor-extension.zip)
        package_name="code-mentor-extension.zip"
    else
        size=$(wc -c < code-mentor-extension.tar.gz)
        package_name="code-mentor-extension.tar.gz"
    fi
    
    size_mb=$((size / 1024 / 1024))
    echo "📦 Package size: ${size_mb} MB"
    echo "📦 Package name: ${package_name}"
    
    echo
    echo "Package contents:"
    echo "- extension/     (Chrome Extension files)"
    echo "- backend/       (Python FastAPI backend)"
    echo "- Documentation and setup scripts"
    echo
    echo "Ready for distribution! 🚀"
else
    echo "❌ Failed to create package"
    echo "Files are available in the 'build' directory"
fi

echo
