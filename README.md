# 🎨 Wallpaper Composer

An intelligent system for compositing wallpapers with room images using wall and occluder masks.

## ✨ Features

- **Smart Composition**: Compositing wallpapers with room images based on wall masks
- **Occluder Removal**: Detection and removal of objects placed on walls
- **Color Adjustment**: Tone matching wallpaper colors with room wall colors
- **Soft Edges**: Creating natural edges with Feather effect
- **Multiple Format Support**: JPG, PNG, WEBP, BMP

## 🚀 Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Install on macOS

```bash
# 1. Clone the project
git clone <repository-url>
cd Wallpaper

# 2. Create virtual environment
python3 -m venv venv
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Prepare folders
mkdir -p data/{rooms,wallpapers,masks,out,COCO_JSON}
```

### Install on Windows

```cmd
# 1. Clone the project
git clone <repository-url>
cd Wallpaper

# 2. Create virtual environment
python -m venv venv
venv\\Scripts\\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Prepare folders
mkdir data\\rooms
mkdir data\\wallpapers
mkdir data\\masks
mkdir data\\out
mkdir data\\COCO_JSON
```

## 📁 Project Structure

```
Wallpaper/
├── compose_wallpapers.py      # Main script
├── coco_to_wall_masks.py      # COCO conversion
├── match_and_rename_walls.py  # Mask matching
├── export_masks.py            # Mask export
├── requirements.txt           # Dependencies
├── README.md                  # Documentation
└── data/
    ├── rooms/                 # Room images
    ├── wallpapers/            # Wallpaper images
    ├── masks/                 # Wall and occluder masks
    ├── out/                   # Final output
    └── COCO_JSON/             # COCO files
        └── result.json
```

## 🎯 Usage

### 1. Data Preparation

#### Room Images
Place room images in the `data/rooms/` folder:
- Supported formats: `.jpg`, `.jpeg`, `.png`, `.bmp`, `.webp`
- Naming: `1.jpg`, `2.jpg`, `3.jpg`, ...

#### Wallpapers
Place wallpaper images in the `data/wallpapers/` folder:
- Supported formats: `.jpg`, `.jpeg`, `.png`, `.bmp`, `.webp`
- Naming: Free (e.g., `wallpaper1.webp`)

#### Masks
The `data/masks/` folder contains sample masks (223 files) that you can use as examples. You can also add your own masks:

**Mode A: Combined Mask**
- `1.png` - Mask with values: 0=background, 1=wall, 2=occluder

**Mode B: Separate Masks**
- `1_wall.png` - Wall mask (white=wall, black=non-wall)
- `1_occluder.png` - Occluder mask (white=occluder, black=non-occluder)

### 2. Running the System

#### Basic Run
```bash
python compose_wallpapers.py
```

#### Run with Custom Settings
```bash
# Number of wallpapers per room
WPP_PER_ROOM=10 python compose_wallpapers.py

# Enable tone matching
USE_TONE_MATCH=1 python compose_wallpapers.py

# Set edge softness
FEATHER_SIGMA=3 python compose_wallpapers.py

# Save debug masks
WRITE_DEBUG=1 python compose_wallpapers.py

# Combine multiple settings
WPP_PER_ROOM=5 USE_TONE_MATCH=1 FEATHER_SIGMA=2 python compose_wallpapers.py
```

### 3. Check Results

Results are saved in the `data/out/` folder:
```
data/out/
├── 1/                    # Room number 1
│   ├── 1__wallpaper1.png
│   ├── 1__wallpaper2.png
│   └── ...
├── 2/                    # Room number 2
└── ...
```

## ⚙️ Settings

| Environment Variable | Description | Default Value |
|---------------------|-------------|---------------|
| `WPP_PER_ROOM` | Number of wallpapers per room | 50 |
| `USE_TONE_MATCH` | Enable tone matching | 0 |
| `USE_POISSON` | Enable advanced blending | 0 |
| `FEATHER_SIGMA` | Edge softness | 2 |
| `WRITE_DEBUG` | Save debug masks | 0 |

## 🛠️ Helper Scripts

### Convert COCO to Masks
```bash
python coco_to_wall_masks.py
```

### Match Masks
```bash
python match_and_rename_walls.py
```

### Export Masks
```bash
python export_masks.py
```

## 🔧 Troubleshooting

### Issue: "No wall mask found"
- Make sure wall mask exists for the room
- Mask filename must match room image name

### Issue: "Cannot read image"
- Image format not supported
- Wrong file path

### Issue: "final_mask is empty"
- Wall mask is empty or occluders cover the entire wall

## 📊 Performance Stats

- **Speed**: About 2-3 images per second
- **Memory**: 2-4 GB for 100 wallpapers
- **Quality**: Original quality output

## 🤝 Contributing

To contribute to the project:
1. Fork the repository
2. Create a new branch
3. Commit your changes
4. Submit a Pull Request

## 📄 License

This project is licensed under the MIT License.

## 📞 Support

To report bugs or request new features, create an issue.

---

**Note**: This system is designed for personal and educational use. For commercial use, please contact the developer.