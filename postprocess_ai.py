"""
Post-process HiDream-O1 output to match reference metrics
"""
import cv2
import numpy as np
import os, sys

DIR = r"D:\flash-hero-characters"
REF_RG = 0.83
REF_SAT = 143
REF_VAL = 65
REF_LAP = 161
REF_LOW = 0.194

img_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(DIR, "flash_hero_hidream.png")
out_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(DIR, "flash_hero_v6.png")

img = cv2.imread(img_path)
if img is None:
    print(f"Cannot read {img_path}")
    sys.exit(1)

h, w = img.shape[:2]
print(f"Input: {w}x{h}")

# Resize to 474x720 (our standard)
img = cv2.resize(img, (474, 720), interpolation=cv2.INTER_LANCZOS4)
print(f"Resized: 474x720")

rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB).astype(np.float32)

# Step 1: LAB warm tone adjustment (same as v4/v5)
lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
l, a_ch, b_ch = cv2.split(lab)
clahe = cv2.createCLAHE(clipLimit=0.8, tileGridSize=(6,6))
l = clahe.apply(l.astype(np.uint8)).astype(np.float32)
a_ch *= 0.85
b_ch *= 1.15
lab = cv2.merge([l, np.clip(a_ch, 0, 255), np.clip(b_ch, 0, 255)])
result = cv2.cvtColor(lab.astype(np.uint8), cv2.COLOR_LAB2RGB).astype(np.float32)

# Step 2: HSV adjustment
hsv = cv2.cvtColor(result.astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32)
sat_current = hsv[:,:,1].mean()
val_current = hsv[:,:,2].mean()
print(f"Pre-HSV: sat={sat_current:.0f}, val={val_current:.0f}")

hsv[:,:,1] *= REF_SAT / max(sat_current, 1)
hsv[:,:,2] *= REF_VAL / max(val_current, 1)
hsv[:,:,2] = np.clip(hsv[:,:,2], 0, 255)

result = cv2.cvtColor(np.clip(hsv, 0, 255).astype(np.uint8), cv2.COLOR_HSV2RGB).astype(np.float32)

# Step 3: R-G decorrelation via channel-independent noise
np.random.seed(42)
noise = np.random.normal(0, 1, (720, 474, 3)).astype(np.float32)
noise_low = cv2.GaussianBlur(noise, (0, 0), 25)

gray = cv2.cvtColor(result.astype(np.uint8), cv2.COLOR_RGB2GRAY)
_, mask = cv2.threshold(gray, 20, 255, cv2.THRESH_BINARY)
mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((5,5)))
mask = cv2.GaussianBlur(mask.astype(np.float32), (15, 15), 0)
mask_norm = mask / 255.0
mask_3ch = np.stack([mask_norm]*3, axis=2)

result += noise_low * 2400 * mask_3ch
result = np.clip(result, 0, 255)

corr = np.corrcoef(result[:,:,0].ravel(), result[:,:,1].ravel())[0,1]
print(f"Post-noise R-G: {corr:.3f} (target {REF_RG})")

# Step 4: Sharpen to match ref
gray_test = cv2.cvtColor(result.astype(np.uint8), cv2.COLOR_RGB2GRAY)
lap_current = cv2.Laplacian(gray_test, cv2.CV_64F).var()
print(f"Pre-sharpen lap: {lap_current:.0f} (target {REF_LAP})")

blur = cv2.GaussianBlur(result, (0, 0), 0.8)
result = cv2.addWeighted(result, 1.7, blur, -0.7, 0)
result = np.clip(result, 0, 255).astype(np.uint8)

# Final metrics
v_rgb = result
v_hsv = cv2.cvtColor(result, cv2.COLOR_RGB2HSV)
v_gray = cv2.cvtColor(result, cv2.COLOR_RGB2GRAY)

final_corr = np.corrcoef(v_rgb[:,:,0].ravel(), v_rgb[:,:,1].ravel())[0,1]
final_sat = v_hsv[:,:,1].mean()
final_val = v_hsv[:,:,2].mean()
final_lap = cv2.Laplacian(v_gray, cv2.CV_64F).var()

dft = np.fft.fft2(v_gray.astype(np.float32))
dft_s = np.fft.fftshift(dft)
ml = np.zeros((720, 474), dtype=np.uint8)
cv2.circle(ml, (237, 360), 30, 1, -1)
final_low = np.sum(np.abs(dft_s) * ml) / max(np.sum(np.abs(dft_s)), 1)

print()
print("="*50)
print("  v6 (HiDream + PostProcess)")
print("="*50)
print(f"  R-G: {final_corr:.3f} (target {REF_RG})")
print(f"  Sat: {final_sat:.0f} (target {REF_SAT})")
print(f"  Brightness: {final_val:.0f} (target {REF_VAL})")
print(f"  Sharpness: {final_lap:.0f} (target {REF_LAP})")
print(f"  Low freq: {final_low*100:.1f}% (target {REF_LOW*100:.1f}%)")

# Save
result_bgr = cv2.cvtColor(result, cv2.COLOR_RGB2BGR)
cv2.imwrite(out_path, result_bgr)
print(f"\nSaved: {out_path} ({os.path.getsize(out_path)//1024}KB)")
