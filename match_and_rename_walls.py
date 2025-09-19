# match_and_rename_walls.py  (simplified and more stable version)
import os, glob, shutil
import cv2
import numpy as np

MASKS_DIR = "data/masks"
DRY_RUN = False  # First dry-run; set to False when everything is OK

def read_bin(path):
    m = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
    if m is None:
        raise RuntimeError(f"Cannot read: {path}")
    return (m > 128).astype(np.uint8)

def base_of(path):
    return os.path.splitext(os.path.basename(path))[0]

# Numeric occluders (should be like 1_occluder.png now)
occl_paths = sorted(glob.glob(os.path.join(MASKS_DIR, "*_occluder.png")))
if not occl_paths:
    print("No *_occluder.png found in", MASKS_DIR)
    raise SystemExit(1)

# All available walls
wall_paths = sorted(glob.glob(os.path.join(MASKS_DIR, "*_wall.png")))
if not wall_paths:
    print("No *_wall.png found in", MASKS_DIR)
    raise SystemExit(1)

# Pre-read walls and group by size
wall_db = []
by_shape = {}
for wp in wall_paths:
    m = read_bin(wp)
    H, W = m.shape
    rec = {"path": wp, "mask": m, "shape": (H, W), "white": int(m.sum())}
    wall_db.append(rec)
    by_shape.setdefault((H, W), []).append(rec)

def iou(a, b):
    inter = np.logical_and(a, b).sum()
    union = np.logical_or(a, b).sum()
    return (inter / union) if union > 0 else 0.0

mapped = []
for op in occl_paths:
    base_num = base_of(op).replace("_occluder", "")
    occl = read_bin(op)
    H, W = occl.shape

    # If we already have a wall with the same name, skip
    direct = os.path.join(MASKS_DIR, f"{base_num}_wall.png")
    if os.path.exists(direct):
        mapped.append((base_num, direct, 1.0, "direct"))
        continue

    # Candidates: first same-shape ones
    cands = by_shape.get((H, W), [])
    # If no same-shape found, consider all walls (with resize for scoring)
    if not cands:
        cands = wall_db

    best = (None, -1.0, None)  # (path, score, resized_mask)
    has_occl = occl.sum() > 0

    for rec in cands:
        wm = rec["mask"]
        if wm.shape != occl.shape:
            wm_r = cv2.resize(wm, (W, H), interpolation=cv2.INTER_NEAREST)
        else:
            wm_r = wm

        if has_occl:
            score = iou(wm_r, occl)  # If occluder is small, this will be low, that's OK
        else:
            # When occluder is empty: score by "white wall area"
            score = wm_r.sum()

        if score > best[1]:
            best = (rec["path"], score, wm_r)

    if best[0] is None:
        print(f"[WARN] No wall match for base '{base_num}'")
        continue

    new_path = os.path.join(MASKS_DIR, f"{base_num}_wall.png")
    if DRY_RUN:
        print(f"[DRY] {os.path.basename(best[0])}  ->  {os.path.basename(new_path)}  (score={best[1]:.3f})")
    else:
        # Copy (if you want to move, use os.rename)
        shutil.copy2(best[0], new_path)
        print(f"[OK] wrote {os.path.basename(new_path)}")

print("\nTip: If logs look reasonable, set DRY_RUN=False and run again.")