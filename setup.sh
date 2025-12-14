#!/bin/bash
# Setup script for Stock Storm View
# Handles venv creation with fallback options

set -e

echo "🚀 Stock Storm View - Setup Script"
echo "=================================="

# Check Python version
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo "✓ Found Python $PYTHON_VERSION"

# Try to create venv
echo ""
echo "Creating virtual environment..."

if python3 -m venv venv 2>/dev/null; then
    echo "✓ Virtual environment created successfully"
else
    echo "⚠️  Standard venv creation failed"
    echo "   Installing python3-venv package..."
    
    # Check if we have sudo access
    if command -v sudo &> /dev/null; then
        echo "   Running: sudo apt install -y python3-venv"
        sudo apt install -y python3-venv
        python3 -m venv venv
        echo "✓ Virtual environment created after installing python3-venv"
    else
        echo "❌ Cannot install python3-venv (no sudo access)"
        echo "   Please run: apt install python3-venv"
        echo "   Or contact your system administrator"
        exit 1
    fi
fi

# Activate venv
echo ""
echo "Activating virtual environment..."
source venv/bin/activate
echo "✓ Virtual environment activated"

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip --quiet
echo "✓ pip upgraded"

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install -r requirements.txt --quiet
echo "✓ Dependencies installed"

echo ""
echo "=================================="
echo "✅ Setup complete!"
echo ""
echo "To run the app:"
echo "  1. source venv/bin/activate"
echo "  2. python app.py"
echo "  3. Open http://localhost:8050"
echo ""
