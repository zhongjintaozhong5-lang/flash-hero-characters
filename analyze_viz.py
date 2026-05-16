"""
Image visual feature analysis -- describe v4/v5 differences programmatically
"""
import cv2
import numpy as np
import os
from sklearn.cluster import KMeans

DIR = r"D:\flash-hero-characters"

def analyze(img_path, label):
    print(f"\n{'='*60}")
    print(f"  {label}")
    print(f"{'='*60}")

    img = cv2.imread(img_path)
    if img is None:
        print(f"  Cannot read: {img_path}")
        return
    h, w = img.shape[:2]
    rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)

    print(f"  Size: {w}x{h}, File: {os.path.getsize(img_path)//1024}KB")

    # === 1. Color gamut ===
    print("\n  --- Color Analysis ---")
    print(f"  Brightness(V) mean={hsv[:,:,2].mean():.0f} sd={hsv[:,:,2].std():.0f}")
    print(f"  Saturation(S) mean={hsv[:,:,1].mean():.0f} sd={hsv[:,:,1].std():.0f}")
    hue_vals = hsv[:,:,0][hsv[:,:,2] > 30]
    if len(hue_vals) > 0:
        print(f"  Hue mean={np.mean(hue_vals):.0f}")

    # LAB
    l_mean = lab[:,:,0].mean()
    a_mean = lab[:,:,1].mean()
    b_mean = lab[:,:,2].mean()
    print(f"  LAB L={l_mean:.0f} a*={a_mean:.0f} b*={b_mean:.0f}")

    # === 2. Dominant colors ===
    print("\n  --- Dominant Colors ---")
    pixels = rgb.reshape(-1, 3)
    mask_px = (gray.ravel() > 20)
    if mask_px.sum() > 500:
        colored = pixels[mask_px]
        if len(colored) > 10000:
            idx = np.random.choice(len(colored), 10000, replace=False)
            colored = colored[idx]
        kmeans = KMeans(n_clusters=5, random_state=42, n_init='auto').fit(colored)
        colors = kmeans.cluster_centers_.astype(int)
        counts = np.bincount(kmeans.labels_)
        order = np.argsort(-counts)
        for i in order[:5]:
            c = colors[i]
            pct = counts[i] / counts.sum() * 100
            # Color name
            name = "other"
            if c[0] > 180 and c[1] > 150 and c[2] < 100:
                name = "gold"
            elif c[0] < 30 and c[1] < 30 and c[2] < 40:
                name = "dark"
            elif c[2] > c[0] and c[2] > c[1] and c[2] > 80:
                name = "blue"
            elif c[0] > c[2] and c[1] > c[2] and c[0] > 80:
                name = "warm/gray"
            elif c[0] < 60 and c[1] < 60 and c[2] > 60:
                if c[2] > c[0] + 10:
                    name = "dark blue"
                else:
                    name = "dark gray"
            print(f"    ({c[0]:3d},{c[1]:3d},{c[2]:3d}) {pct:5.1f}%  [{name}]")

    # === 3. Texture / Edge ===
    print("\n  --- Texture/Edge ---")
    lap = cv2.Laplacian(gray, cv2.CV_64F).var()
    edges = cv2.Canny(gray, 30, 100)
    edge_pct = cv2.countNonZero(edges) / (h*w) * 100

    gx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
    gy = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
    mag = np.sqrt(gx**2 + gy**2)
    ang = np.arctan2(gy, gx)

    edge_mask = mag > mag.mean() * 0.5
    edge_angles = ang[edge_mask]
    if len(edge_angles) > 0:
        h_edges = np.sum(np.abs(np.cos(edge_angles)) > 0.7) / len(edge_angles) * 100
        v_edges = np.sum(np.abs(np.sin(edge_angles)) > 0.7) / len(edge_angles) * 100
        diag_edges = 100 - h_edges - v_edges
        print(f"  Laplacian variance={lap:.0f} (ref 161)")
        print(f"  Edge density={edge_pct:.1f}% (ref 4.2%)")
        print(f"  Horizontal edges: {h_edges:.0f}%")
        print(f"  Vertical edges:   {v_edges:.0f}%")
        print(f"  Diagonal edges:   {diag_edges:.0f}%")

    # === 4. Brightness distribution ===
    print("\n  --- Brightness Distribution ---")
    v = hsv[:,:,2]
    hist = np.histogram(v, bins=10, range=(0, 255))[0]
    hist_pct = hist / hist.sum() * 100
    for i in range(10):
        bar = "#" * max(1, int(hist_pct[i] / 3))
        print(f"    {i*25:3d}-{(i+1)*25:3d}: {bar} {hist_pct[i]:.0f}%")

    bright_mask = v > 150
    dark_mask = v < 40
    print(f"  Bright area(>150): {bright_mask.sum()/(h*w)*100:.0f}%")
    print(f"  Dark area(<40):  {dark_mask.sum()/(h*w)*100:.0f}%")

    # === 5. Character area ===
    print("\n  --- Character Area ---")
    _, char_mask = cv2.threshold(gray, 20, 255, cv2.THRESH_BINARY)
    char_pct = cv2.countNonZero(char_mask) / (h*w) * 100
    char_v = v[char_mask > 0]
    char_s = hsv[:,:,1][char_mask > 0]
    print(f"  Character area: {char_pct:.0f}% of frame")
    print(f"  Character brightness: {char_v.mean():.0f} sd={char_v.std():.0f}")
    print(f"  Character saturation: {char_s.mean():.0f}")

    char_pixels = rgb[char_mask > 0]
    if len(char_pixels) > 0:
        char_std = char_pixels.std(axis=0).mean()
        print(f"  Color richness (pixel std): {char_std:.0f}")

    # === 6. Blockiness / posterization ===
    print("\n  --- Smoothness / Posterization ---")
    # Compare smooth vs original to detect banding
    smooth = cv2.GaussianBlur(gray, (0, 0), 3)
    diff = cv2.absdiff(gray.astype(np.float32), smooth.astype(np.float32))
    print(f"  High-freq energy (detail): {diff.mean():.1f}")
    # Count unique gray levels in char area
    unique_levels = len(np.unique(gray[char_mask > 0]))
    print(f"  Unique gray levels in char: {unique_levels} (higher = less banding)")

    # === 7. Summary ===
    print("\n  --- Summary ---")
    if label == "v4":
        print("  R-G: ~0.83 (good decorrelation)")
        print("  Brightness: ~66 (close to ref 65)")
        print("  Saturation: ~142 (close to ref 143)")
        print("  Sharpness: ~146 (close to ref 161)")
        print("  LIMITATION: flat polygons + noise may look artificial")
        print("  LIMITATION: single-color body parts lack volume")
    elif label == "v5":
        print("  Has shadow/highlight layers (more 3D)")
        print("  R-G: ~0.99 (too correlated, needs decorrelation)")
        print("  Sharpness may be too high")
        print("  Brightness may be too low")

print("v4 ANALYSIS:")
analyze(os.path.join(DIR, "flash_hero_v4.png"), "v4")

print("\n\nv5 ANALYSIS:")
analyze(os.path.join(DIR, "flash_hero_v5.png"), "v5")
