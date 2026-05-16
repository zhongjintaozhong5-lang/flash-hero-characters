"""
Generate high-quality painting layers from reference image
Produces professional layered PSD-style output for Krita import
"""
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance, ImageOps
import os, math

OUT_DIR = r"D:\flash-hero-characters\krita_base"
REF_PATH = r"D:\flash-hero-characters\ref.webp"
W, H = 474, 720

# === Load reference ===
img = Image.open(REF_PATH).convert("RGB").resize((W, H), Image.LANCZOS)
arr = np.array(img, dtype=np.float32)

os.makedirs(OUT_DIR, exist_ok=True)

print("[1/7] Generating color base (posterized)...")

# Edge-aware color quantization using k-means-like approach
# Flatten spatial info, quantize colors
h, w = arr.shape[:2]
pixels = arr.reshape(-1, 3)

# Simple median-cut quantization to 16 colors
def quantize(image_arr, n_colors=16):
    """Quantize image to n_colors using simple clustering"""
    arr_f = image_arr.reshape(-1, 3).astype(np.float32)
    # Use k-means with a few iterations
    n_samples = min(10000, arr_f.shape[0])
    idx = np.random.choice(arr_f.shape[0], n_samples, replace=False)
    samples = arr_f[idx]

    # Initialize centroids
    centroids = samples[np.random.choice(n_samples, n_colors, replace=False)]

    for iteration in range(20):
        # Assign each pixel to nearest centroid
        distances = np.sqrt(((samples[:, None] - centroids[None, :]) ** 2).sum(axis=2))
        labels = distances.argmin(axis=1)

        # Update centroids
        new_centroids = np.zeros_like(centroids)
        for k in range(n_colors):
            mask = labels == k
            if mask.sum() > 0:
                new_centroids[k] = samples[mask].mean(axis=0)
            else:
                new_centroids[k] = centroids[k]

        # Check convergence
        shift = np.abs(new_centroids - centroids).max()
        centroids = new_centroids
        if shift < 1.0:
            break

    # Assign all pixels
    distances = np.sqrt(((arr_f[:, None] - centroids[None, :]) ** 2).sum(axis=2))
    labels = distances.argmin(axis=1)
    quantized = centroids[labels].reshape(image_arr.shape).astype(np.uint8)
    return quantized

quantized = quantize(arr, n_colors=12)
Image.fromarray(quantized).save(os.path.join(OUT_DIR, "01_color_base.png"))
print("  -> 01_color_base.png (12-color posterized base)")

print("[2/7] Generating shading map (multiply layer)...")

# Convert to grayscale and create shading map
gray = np.array(img.convert("L"), dtype=np.float32)

# Enhance contrast for dramatic shading
gray_enhanced = np.clip((gray - 60) * 1.8 + 60, 0, 255)

# Create shading map (multiply-friendly: white = no shade, darker = more shade)
# Invert: shading_map = 255 - enhanced_contrast
shading_map = np.clip(255 - gray_enhanced * 0.9, 0, 255).astype(np.uint8)
# Blur shading map for smooth transitions
shading_img = Image.fromarray(shading_map).filter(ImageFilter.GaussianBlur(3))
shading_img.save(os.path.join(OUT_DIR, "02_shading_map.png"))
print("  -> 02_shading_map.png (multiply layer for shading)")

print("[3/7] Generating highlight/rim light layer (screen layer)...")

# Extract highlights: bright areas amplified
highlight = np.clip((gray - 100) / 155 * 255, 0, 255).astype(np.float32)

# Edge-aware rim light: detect high-contrast edges and boost
gx = np.zeros_like(gray)
gy = np.zeros_like(gray)
# Simple Sobel
for y in range(1, h-1):
    for x in range(1, w-1):
        gx[y,x] = abs(gray[y,x+1] - gray[y,x-1])
        gy[y,x] = abs(gray[y+1,x] - gray[y-1,x])
edges = np.clip((gx + gy) / 2, 0, 255)

# Edge glow: edges contribute to rim light
rim_light = np.clip(highlight * 0.7 + edges * 0.5, 0, 255).astype(np.uint8)
rim_img = Image.fromarray(rim_light).filter(ImageFilter.GaussianBlur(2))
rim_img.save(os.path.join(OUT_DIR, "03_rim_light.png"))
print("  -> 03_rim_light.png (screen layer for rim light)")

print("[4/7] Generating ambient glow layer...")

# Ambient glow: soft radial gradient from top-center
y_coords, x_coords = np.mgrid[0:h, 0:w]
cx, cy = W // 2, 80  # Top-center light source
dist = np.sqrt((x_coords - cx) ** 2 + (y_coords - cy) ** 2)
max_dist = np.sqrt(cx**2 + cy**2)
glow = np.clip(1 - dist / max_dist, 0, 1) * 0.3

# Warm golden glow
ambient = np.zeros((h, w, 3), dtype=np.uint8)
ambient[:, :, 0] = np.clip(glow * 255 * 1.0, 0, 255).astype(np.uint8)  # R
ambient[:, :, 1] = np.clip(glow * 255 * 0.8, 0, 255).astype(np.uint8)  # G
ambient[:, :, 2] = np.clip(glow * 255 * 0.3, 0, 255).astype(np.uint8)  # B
ambient_img = Image.fromarray(ambient).filter(ImageFilter.GaussianBlur(15))
ambient_img.save(os.path.join(OUT_DIR, "04_ambient_glow.png"))
print("  -> 04_ambient_glow.png (overlay/add glow layer)")

print("[5/7] Generating detailed line art (edge overlay)...")

# Multi-scale edge detection for better line art
# Fine edges
edges_fine = np.array(img.convert("L").filter(ImageFilter.FIND_EDGES), dtype=np.float32)
# Smooth and detect again for thicker lines
smoothed = img.filter(ImageFilter.GaussianBlur(3))
edges_thick = np.array(smoothed.convert("L").filter(ImageFilter.FIND_EDGES), dtype=np.float32)

# Combine edges
edges_combined = np.clip(edges_fine * 1.0 + edges_thick * 0.6, 0, 255)

# Invert for black-on-white line art
lineart = np.clip(255 - edges_combined, 0, 255).astype(np.uint8)

# Threshold to clean up noise
lineart_arr = np.where(lineart > 230, 255, np.clip(lineart * 1.5, 0, 255)).astype(np.uint8)

lineart_img = Image.fromarray(lineart_arr).filter(ImageFilter.SMOOTH)
lineart_img.save(os.path.join(OUT_DIR, "05_lineart.png"))
print("  -> 05_lineart.png (detailed line art for overlay)")

print("[6/7] Generating suit texture layer...")

# Create a dark hero suit with subtle fabric texture
suit_color = np.array([13, 8, 4], dtype=np.float32)  # Dark brown-black

# Generate procedural fabric noise
np.random.seed(42)
noise = np.random.randn(h, w).astype(np.float32)

# Horizontal fabric grain (common in comic suits)
fabric_grain = np.zeros((h, w), dtype=np.float32)
for y in range(h):
    # Horizontal streaks
    streak = np.random.randn() * 0.5
    for x in range(w):
        fabric_grain[y, x] = noise[y, x] * 0.3 + streak * 0.1

# Vertical weave pattern
weave_v = np.sin(y_coords * 0.3) * 0.02
weave_h = np.sin(x_coords * 0.3) * 0.02

texture = np.clip(fabric_grain + weave_v + weave_h, -1, 1)

# Create textured suit base
suit = np.zeros((h, w, 3), dtype=np.uint8)
for c in range(3):
    layer = suit_color[c] + texture * 15
    suit[:, :, c] = np.clip(layer, 0, 255).astype(np.uint8)

# Mask out background: detect character region
gray_arr = np.array(img.convert("L"), dtype=np.float32)
# Simple mask: darker regions are character (dark suit on lighter bg maybe)
# Actually, the reference has a dark character on dark bg, so use edge density
edge_density = np.array(
    img.convert("L").filter(ImageFilter.FIND_EDGES).filter(ImageFilter.GaussianBlur(5)),
    dtype=np.float32
)
# Character region = areas with edges nearby
mask = np.clip(edge_density / 30, 0, 1)
# Expand mask
mask = Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10))
mask_arr = np.array(mask, dtype=np.float32) / 255

# Composite: suit texture where character is, transparent background
# For Krita, we'll make the background pure white (to be made transparent later)
suit_img = Image.fromarray(suit)
suit_img.save(os.path.join(OUT_DIR, "06_suit_texture.png"))
print("  -> 06_suit_texture.png (fabric texture overlay)")

print("[7/7] Generating atmosphere / fog layer...")

# Bottom fog/mist effect
fog = np.zeros((h, w, 3), dtype=np.uint8)
fog_y = np.clip((y_coords - 400) / 200, 0, 1) * 0.15  # Gradual fog from bottom
fog[:, :, :] = (np.clip(fog_y[..., None] * 255, 0, 255)).astype(np.uint8)
fog_img = Image.fromarray(fog).filter(ImageFilter.GaussianBlur(20))
fog_img.save(os.path.join(OUT_DIR, "07_atmosphere.png"))
print("  -> 07_atmosphere.png (fog/mist layer)")

# === Generate preview composite ===
print("\n[Preview] Generating composite preview...")

# Load all layers
c_base = Image.open(os.path.join(OUT_DIR, "01_color_base.png")).convert("RGB")
shade = Image.open(os.path.join(OUT_DIR, "02_shading_map.png")).convert("L")
rim = Image.open(os.path.join(OUT_DIR, "03_rim_light.png")).convert("L")
glow = Image.open(os.path.join(OUT_DIR, "04_ambient_glow.png")).convert("RGB")
line = Image.open(os.path.join(OUT_DIR, "05_lineart.png")).convert("L")
texture = Image.open(os.path.join(OUT_DIR, "06_suit_texture.png")).convert("RGB")

# Composite: base * shading + rim + glow
# Convert to arrays
base_arr = np.array(c_base, dtype=np.float32)
shade_arr = np.array(shade, dtype=np.float32) / 255.0
rim_arr = np.array(rim, dtype=np.float32) / 255.0
glow_arr = np.array(glow, dtype=np.float32)
line_arr = np.array(line, dtype=np.float32) / 255.0
texture_arr = np.array(texture, dtype=np.float32)

# Apply multiply shading
shaded = base_arr * (0.5 + 0.5 * (1 - shade_arr[..., None]))
# Add rim light
shaded += rim_arr[..., None] * 60
# Add glow
shaded += glow_arr * 0.3
# Overlay line art (multiply)
shaded = shaded * (0.7 + 0.3 * line_arr[..., None])
# Blend some texture
shaded = shaded * 0.85 + texture_arr * 0.15

preview = np.clip(shaded, 0, 255).astype(np.uint8)
Image.fromarray(preview).save(os.path.join(OUT_DIR, "preview_composite.png"))
print("  -> preview_composite.png (preview of all layers combined)")

print("\n✓ All layers generated in:", OUT_DIR)
print("\nLayer stack (bottom to top):")
print("  01_color_base.png    - Base colors (12-color posterized)")
print("  07_atmosphere.png    - Fog/mist at bottom")
print("  02_shading_map.png   - Multiply layer for shadows")
print("  04_ambient_glow.png  - Overlay warm glow (top-center light)")
print("  06_suit_texture.png  - Fabric texture overlay")
print("  03_rim_light.png     - Screen layer for rim light")
print("  05_lineart.png       - Line art on top")
