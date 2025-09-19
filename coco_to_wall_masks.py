import os, json
import numpy as np
import cv2
from pycocotools.coco import COCO
from pycocotools import mask as maskUtils

COCO_JSON = "data/COCO_JSON/result.json"  # COCO Export file path
ROOMS_DIR = "data/rooms"                     # Main images
OUT_MASKS = "data/masks"                     # Where to save masks

WALL_CLASS_NAME = "wall"                     # Wall class name in project

os.makedirs(OUT_MASKS, exist_ok=True)

coco = COCO(COCO_JSON)

# Find wall class id
cat_ids = coco.getCatIds(catNms=[WALL_CLASS_NAME])
if not cat_ids:
    raise RuntimeError(f"Class '{WALL_CLASS_NAME}' not found in COCO categories.")
wall_cat_id = cat_ids[0]

# Map image_id -> file_name
imgs = coco.loadImgs(coco.getImgIds())
img_map = {img["id"]: img["file_name"] for img in imgs}

for img_id, file_name in img_map.items():
    # Read dimensions from the image itself (reliable)
    room_path = os.path.join(ROOMS_DIR, file_name)
    if not os.path.exists(room_path):
        print(f"[WARN] room not found for {file_name}; skipping")
        continue
    h, w = cv2.imread(room_path, cv2.IMREAD_COLOR).shape[:2]

    ann_ids = coco.getAnnIds(imgIds=[img_id], catIds=[wall_cat_id], iscrowd=None)
    anns = coco.loadAnns(ann_ids)

    mask = np.zeros((h, w), dtype=np.uint8)
    for ann in anns:
        rle = None
        if "segmentation" in ann:
            seg = ann["segmentation"]
            if isinstance(seg, list):
                # polygons
                rles = maskUtils.frPyObjects(seg, h, w)
                rle = maskUtils.merge(rles)
            elif isinstance(seg, dict) and "counts" in seg:
                # already RLE
                rle = seg
        if rle is not None:
            m = maskUtils.decode(rle)
            mask = np.maximum(mask, (m.astype(np.uint8) * 1))

    base = os.path.splitext(file_name)[0]
    out_path = os.path.join(OUT_MASKS, f"{base}_wall.png")
    cv2.imwrite(out_path, (mask * 255))
    print(f"[OK] wrote wall mask: {out_path}")