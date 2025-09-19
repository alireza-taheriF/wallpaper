import os, glob, sys
import cv2
import numpy as np

# ===== Paths =====
ROOMS_DIR = "data/rooms"
MASKS_DIR = "data/masks"
WPS_DIR   = "data/wallpapers"
OUT_DIR   = "data/out"

# ===== Settings =====
WALLPAPERS_PER_ROOM = int(os.environ.get("WPP_PER_ROOM", "50"))
USE_TONE_MATCH = os.environ.get("USE_TONE_MATCH", "0") == "1"   # 1 or 0
USE_POISSON    = os.environ.get("USE_POISSON", "0") == "1"      # 1 or 0
FEATHER_SIGMA  = float(os.environ.get("FEATHER_SIGMA", "2"))    # feather amount on edges
WRITE_DEBUG    = os.environ.get("WRITE_DEBUG", "0") == "1"      # save final mask

# ===== Helpers =====
def read_image(path):
    img = cv2.imread(path, cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError(f"Cannot read image: {path}")
    return img

def list_images(folder, exts=(".jpg",".jpeg",".png",".bmp",".webp")):
    files = []
    for e in exts:
        files.extend(glob.glob(os.path.join(folder, f"*{e}")))
    return sorted(files)

def basename_wo_ext(p):
    return os.path.splitext(os.path.basename(p))[0]

def load_masks_auto(base_name):
    """
    Automatic attempt to load masks:
    Mode A) Single mask with numeric classes (0=bg,1=wall,2=occluder): {base}.png
    Mode B) Two separate masks: {base}_wall.png and/or {base}_occluder.png
    Output: wall_mask, occl_mask as uint8 in range {0,1}
    """
    single = os.path.join(MASKS_DIR, f"{base_name}.png")
    wall_mask = None
    occl_mask = None

    if os.path.exists(single):
        m = cv2.imread(single, cv2.IMREAD_UNCHANGED)
        if m is None:
            raise ValueError(f"Cannot read mask: {single}")
        if len(m.shape) == 2:
            wall_mask = (m == 1).astype(np.uint8)
            occl_mask = (m == 2).astype(np.uint8)
        else:
            b,g,r = cv2.split(m)
            wall_mask = (b > 128).astype(np.uint8)
            occl_mask = (r > 128).astype(np.uint8)

    if wall_mask is None:
        for p in [
            os.path.join(MASKS_DIR, f"{base_name}_wall.png"),
            os.path.join(MASKS_DIR, f"{base_name}-wall.png"),
            os.path.join(MASKS_DIR, f"{base_name}.wall.png"),
        ]:
            if os.path.exists(p):
                w = cv2.imread(p, cv2.IMREAD_GRAYSCALE)
                if w is None:
                    raise ValueError(f"Cannot read wall mask: {p}")
                wall_mask = (w > 128).astype(np.uint8)
                break

    if occl_mask is None:
        for p in [
            os.path.join(MASKS_DIR, f"{base_name}_occluder.png"),
            os.path.join(MASKS_DIR, f"{base_name}-occluder.png"),
            os.path.join(MASKS_DIR, f"{base_name}.occluder.png"),
        ]:
            if os.path.exists(p):
                o = cv2.imread(p, cv2.IMREAD_GRAYSCALE)
                if o is None:
                    raise ValueError(f"Cannot read occluder mask: {p}")
                occl_mask = (o > 128).astype(np.uint8)
                break

    if wall_mask is None:
        raise ValueError(f"No wall mask found for base '{base_name}' in {MASKS_DIR}")

    if occl_mask is None:
        occl_mask = np.zeros_like(wall_mask, dtype=np.uint8)

    return wall_mask, occl_mask

def feather(mask, k=5):
    if k <= 0:
        return mask.astype(np.float32)
    maskf = mask.astype(np.float32)
    maskf = cv2.GaussianBlur(maskf, (0, 0), k)
    maskf = np.clip(maskf, 0, 1)
    return maskf

def tone_match_simple(wp, room, wall_mask):
    """
    Simple tone matching: adjusts wallpaper channel gain to match average wall color in room.
    """
    wall_mask3 = np.repeat(wall_mask[..., None], 3, axis=2).astype(bool)
    room_wall = room.copy()
    room_wall[~wall_mask3] = 0

    denom = wall_mask.sum() + 1e-6
    mean_room = np.array([room_wall[..., c].sum() / denom for c in range(3)], dtype=np.float32)
    mean_wp   = np.array([wp[..., c].mean() for c in range(3)], dtype=np.float32)

    gain = (mean_room + 1.0) / (mean_wp + 1.0)
    matched = np.clip(wp.astype(np.float32) * gain, 0, 255).astype(np.uint8)
    return matched

def composite(room_bgr, wp_bgr, final_mask, use_tone_match=False, use_poisson=False):
    H, W = room_bgr.shape[:2]
    wp_resized = cv2.resize(wp_bgr, (W, H), interpolation=cv2.INTER_CUBIC)

    if use_tone_match:
        wp_resized = tone_match_simple(wp_resized, room_bgr, final_mask)

    # feather on edges
    alpha = feather(final_mask, k=FEATHER_SIGMA)[..., None]  # float32 0..1
    comp = (alpha * wp_resized.astype(np.float32) + (1 - alpha) * room_bgr.astype(np.float32)).astype(np.uint8)

    if use_poisson:
        ys, xs = np.where(final_mask > 0.5)
        if len(xs) > 0:
            center = (int(xs.mean()), int(ys.mean()))
            mask255 = (final_mask * 255).astype(np.uint8)
            comp = cv2.seamlessClone(wp_resized, room_bgr, mask255, center, cv2.NORMAL_CLONE)

    return comp

def main():
    rooms = list_images(ROOMS_DIR)
    wps   = list_images(WPS_DIR)

    if not rooms:
        print(f"No room images in {ROOMS_DIR}")
        sys.exit(1)
    if not wps:
        print(f"No wallpapers in {WPS_DIR}")
        sys.exit(1)

    os.makedirs(OUT_DIR, exist_ok=True)

    for r_i, room_path in enumerate(rooms, 1):
        room = read_image(room_path)
        base = basename_wo_ext(room_path)
        H, W = room.shape[:2]

        try:
            wall_mask, occl_mask = load_masks_auto(base)
        except Exception as e:
            print(f"[WARN] Skip '{base}': {e}")
            continue

        # --- Resize masks to match room (no antialiasing) ---
        if wall_mask.shape != (H, W):
            wall_mask = cv2.resize(wall_mask.astype(np.uint8), (W, H), interpolation=cv2.INTER_NEAREST)
            wall_mask = (wall_mask > 0).astype(np.uint8)

        if occl_mask.shape != (H, W):
            occl_mask = cv2.resize(occl_mask.astype(np.uint8), (W, H), interpolation=cv2.INTER_NEAREST)
            occl_mask = (occl_mask > 0).astype(np.uint8)

        # If wall becomes empty, skip this room
        if wall_mask.sum() == 0:
            print(f"[WARN] Skip '{base}': empty wall mask after resize")
            continue

        # Remove collision halo with foreground objects (morphology)
        kernel = np.ones((3,3), np.uint8)
        occl_mask = cv2.dilate(occl_mask, kernel, iterations=1)
        wall_mask = cv2.erode(wall_mask, kernel, iterations=1)

        # Final mask = wall - foreground objects
        final_mask = wall_mask.astype(np.float32) - occl_mask.astype(np.float32)
        final_mask[final_mask < 0] = 0
        final_mask[final_mask > 1] = 1

        if final_mask.sum() == 0:
            print(f"[WARN] Skip '{base}': final_mask is empty")
            continue

        if WRITE_DEBUG:
            dbg = (final_mask * 255).astype(np.uint8)
            cv2.imwrite(os.path.join(OUT_DIR, f"{base}_DEBUG_final_mask.png"), dbg)
            print(f"[DBG] {base}: wall_sum={int(wall_mask.sum())} occl_sum={int(occl_mask.sum())} final_sum={float(final_mask.sum())}")

        # Only WALLPAPERS_PER_ROOM wallpapers per room
        count = 0
        room_out_dir = os.path.join(OUT_DIR, base)
        os.makedirs(room_out_dir, exist_ok=True)

        for wp_path in wps:
            if count >= WALLPAPERS_PER_ROOM:
                break

            wp = read_image(wp_path)

            comp = composite(
                room_bgr=room,
                wp_bgr=wp,
                final_mask=final_mask,
                use_tone_match=USE_TONE_MATCH,
                use_poisson=USE_POISSON
            )

            out_name = f"{base}__{basename_wo_ext(wp_path)}.png"
            out_path = os.path.join(room_out_dir, out_name)
            cv2.imwrite(out_path, comp)
            count += 1

        print(f"[OK] {base}: wrote {count} composites → {room_out_dir}")

if __name__ == "__main__":
    main()