#!/bin/bash

echo "Starting Code Mentor Agent Backend..."
echo

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    echo "Please install Python 3.8+ and try again"
    exit 1
fi

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "Error: Failed to create virtual environment"
        exit 1
    fi
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies if not already installed
if ! pip list | grep -q "fastapi"; then
    echo "Installing dependencies..."
    pip install -r requirements.txt
    if [ $? -ne 0 ]; then
        echo "Error: Failed to install dependencies"
        exit 1
    fi
fi

# Check for .env file
if [ ! -f ".env" ]; then
    echo "Warning: .env file not found"
    echo "Please copy .env.example to .env and set your OPENAI_API_KEY"
    echo
    if [ -f ".env.example" ]; then
        cp .env.example .env
        echo "Created .env file from template"
        echo "Please edit .env and set your OPENAI_API_KEY"
        read -p "Press enter to continue..."
    fi
fi

# Start the server
echo "Starting FastAPI server..."
python main.py
