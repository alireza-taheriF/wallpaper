import json, os
import numpy as np
import cv2
from tqdm import tqdm

JSON_PATH = "data/COCO_JSON/result.json"
MASKS_DIR = "data/masks"
ROOMS_DIR = "data/rooms"

os.makedirs(MASKS_DIR, exist_ok=True)

with open(JSON_PATH, "r") as f:
    coco = json.load(f)

images = {img["id"]: img for img in coco["images"]}
categories = {cat["id"]: cat["name"] for cat in coco["categories"]}

for ann in tqdm(coco["annotations"]):
    img_info = images[ann["image_id"]]
    fname = os.path.basename(img_info["file_name"])
    base, _ = os.path.splitext(fname)

    H, W = img_info["height"], img_info["width"]

    mask = np.zeros((H, W), dtype=np.uint8)

    # segmentation data is a list of polygon points
    for seg in ann["segmentation"]:
        pts = np.array(seg, dtype=np.int32).reshape(-1, 2)
        cv2.fillPoly(mask, [pts], 1)

    cat_name = categories[ann["category_id"]]

    if cat_name == "wall":
        out_path = os.path.join(MASKS_DIR, f"{base}_wall.png")
    elif cat_name == "occluder":
        out_path = os.path.join(MASKS_DIR, f"{base}_occluder.png")
    else:
        continue

    # If it already existed, OR them
    if os.path.exists(out_path):
        prev = cv2.imread(out_path, cv2.IMREAD_GRAYSCALE)
        mask = np.clip(prev + mask, 0, 1)

    cv2.imwrite(out_path, mask * 255)