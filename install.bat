@echo off
REM Wallpaper Composer Installation Script for Windows

echo 🎨 Wallpaper Composer Installation Script
echo ========================================

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed. Please install Python 3.8 or higher.
    pause
    exit /b 1
)

echo ✅ Python found

REM Create virtual environment
echo 📦 Creating virtual environment...
python -m venv venv

REM Activate virtual environment
echo 🔧 Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo ⬆️ Upgrading pip...
python -m pip install --upgrade pip

REM Install requirements
echo 📚 Installing dependencies...
pip install -r requirements.txt

REM Create data directories
echo 📁 Creating data directories...
mkdir data\rooms
mkdir data\wallpapers
mkdir data\masks
mkdir data\out
mkdir data\COCO_JSON

echo.
echo 🎉 Installation completed successfully!
echo.
echo To use the system:
echo 1. Activate virtual environment: venv\Scripts\activate
echo 2. Add your room images to data\rooms\
echo 3. Add your wallpapers to data\wallpapers\
echo 4. Add your masks to data\masks\
echo 5. Run: python compose_wallpapers.py
echo.
echo For more information, see README.md
pause
