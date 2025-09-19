#!/usr/bin/env python3
"""
Example usage of Wallpaper Composer
This script demonstrates how to use the system programmatically
"""

import os
import subprocess
import sys

def run_compose_wallpapers(wpp_per_room=5, use_tone_match=False, feather_sigma=2, write_debug=False):
    """
    Run the wallpaper composition system with custom parameters
    
    Args:
        wpp_per_room (int): Number of wallpapers per room
        use_tone_match (bool): Enable tone matching
        feather_sigma (float): Feather sigma for edge smoothing
        write_debug (bool): Write debug masks
    """
    
    # Set environment variables
    env = os.environ.copy()
    env['WPP_PER_ROOM'] = str(wpp_per_room)
    env['USE_TONE_MATCH'] = '1' if use_tone_match else '0'
    env['FEATHER_SIGMA'] = str(feather_sigma)
    env['WRITE_DEBUG'] = '1' if write_debug else '0'
    
    # Run the composition script
    try:
        result = subprocess.run([sys.executable, 'compose_wallpapers.py'], 
                              env=env, capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Composition completed successfully!")
            print(result.stdout)
        else:
            print("❌ Error occurred:")
            print(result.stderr)
            
    except Exception as e:
        print(f"❌ Error running composition: {e}")

def check_data_directories():
    """Check if required data directories exist and have content"""
    
    required_dirs = ['data/rooms', 'data/wallpapers', 'data/masks']
    
    for dir_path in required_dirs:
        if not os.path.exists(dir_path):
            print(f"❌ Directory {dir_path} does not exist")
            return False
        
        files = [f for f in os.listdir(dir_path) if not f.startswith('.')]
        if not files:
            print(f"⚠️ Directory {dir_path} is empty")
            return False
        
        print(f"✅ Directory {dir_path} has {len(files)} files")
    
    return True

def main():
    """Main example function"""
    
    print("🎨 Wallpaper Composer - Example Usage")
    print("=" * 40)
    
    # Check data directories
    print("\n📁 Checking data directories...")
    if not check_data_directories():
        print("\n❌ Please ensure all data directories exist and contain files")
        print("Required directories:")
        print("- data/rooms/ (room images)")
        print("- data/wallpapers/ (wallpaper images)")
        print("- data/masks/ (wall and occluder masks)")
        return
    
    # Example 1: Basic composition
    print("\n🎯 Example 1: Basic composition (5 wallpapers per room)")
    run_compose_wallpapers(wpp_per_room=5)
    
    # Example 2: With tone matching
    print("\n🎨 Example 2: With tone matching")
    run_compose_wallpapers(wpp_per_room=3, use_tone_match=True)
    
    # Example 3: With debug output
    print("\n🔍 Example 3: With debug masks")
    run_compose_wallpapers(wpp_per_room=2, write_debug=True)
    
    print("\n🎉 All examples completed!")
    print("Check the 'data/out/' directory for results")

if __name__ == "__main__":
    main()
