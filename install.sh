#!/bin/bash

# Wallpaper Composer Installation Script for macOS/Linux

echo "🎨 Wallpaper Composer Installation Script"
echo "========================================"

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

# Check Python version
python_version=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
required_version="3.8"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then
    echo "❌ Python $python_version is installed, but Python $required_version or higher is required."
    exit 1
fi

echo "✅ Python $python_version found"

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "⬆️ Upgrading pip..."
pip install --upgrade pip

# Install requirements
echo "📚 Installing dependencies..."
pip install -r requirements.txt

# Create data directories
echo "📁 Creating data directories..."
mkdir -p data/{rooms,wallpapers,masks,out,COCO_JSON}

echo ""
echo "🎉 Installation completed successfully!"
echo ""
echo "To use the system:"
echo "1. Activate virtual environment: source venv/bin/activate"
echo "2. Add your room images to data/rooms/"
echo "3. Add your wallpapers to data/wallpapers/"
echo "4. Add your masks to data/masks/"
echo "5. Run: python compose_wallpapers.py"
echo ""
echo "For more information, see README.md"
