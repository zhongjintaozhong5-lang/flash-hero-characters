"""
Gentle post-processing for AI-generated image
Just subtle color grading, no aggressive noise or sharpening
"""
import cv2
import numpy as np
import os

img = cv2.imread(r"D:\flash-hero-characters\flash_hero_hidream.png")
if img is None:
    print("Cannot read image")
    exit(1)

h, w = img.shape[:2]

# Resize to standard
img = cv2.resize(img, (474, 720), interpolation=cv2.INTER_AREA)

rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB).astype(np.float32)

# Gentle LAB warm
lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
l, a_ch, b_ch = cv2.split(lab)
a_ch = a_ch * 0.9
b_ch = b_ch * 1.1
lab = cv2.merge([l, np.clip(a_ch, 0, 255), np.clip(b_ch, 0, 255)])
result = cv2.cvtColor(lab.astype(np.uint8), cv2.COLOR_LAB2RGB)

# Gentle saturation bump
hsv = cv2.cvtColor(result, cv2.COLOR_RGB2HSV).astype(np.float32)
hsv[:,:,1] = np.clip(hsv[:,:,1] * 1.1, 0, 255)
result = cv2.cvtColor(np.clip(hsv, 0, 255).astype(np.uint8), cv2.COLOR_HSV2RGB)

# Very light sharpen
blur = cv2.GaussianBlur(result, (0, 0), 0.5)
result = cv2.addWeighted(result, 1.1, blur, -0.1, 0)
result = np.clip(result, 0, 255).astype(np.uint8)

# Add canvas grain (very subtle)
np.random.seed(42)
texture = np.random.normal(128, 15, (720, 474)).astype(np.float32)
texture = cv2.GaussianBlur(texture, (0, 0), 0.5)
gray = cv2.cvtColor(result, cv2.COLOR_RGB2GRAY)
_, mask = cv2.threshold(gray, 20, 255, cv2.THRESH_BINARY)
mask_f = cv2.GaussianBlur(mask.astype(np.float32), (7, 7), 0) / 255.0

result_f = result.astype(np.float32)
for c in range(3):
    result_f[:,:,c] *= (1 + (texture - 128) / 128 * mask_f * 0.05)
result = np.clip(result_f, 0, 255).astype(np.uint8)

# Metrics
v_hsv = cv2.cvtColor(result, cv2.COLOR_RGB2HSV)
v_gray = cv2.cvtColor(result, cv2.COLOR_RGB2GRAY)
corr = np.corrcoef(result[:,:,0].ravel(), result[:,:,1].ravel())[0,1]
print(f"R-G: {corr:.3f}")
print(f"Sat: {v_hsv[:,:,1].mean():.0f}")
print(f"Brightness: {v_hsv[:,:,2].mean():.0f}")
print(f"Sharpness: {cv2.Laplacian(v_gray, cv2.CV_64F).var():.0f}")

out_path = r"D:\flash-hero-characters\flash_hero_v6.png"
result_bgr = cv2.cvtColor(result, cv2.COLOR_RGB2BGR)
cv2.imwrite(out_path, result_bgr)
print(f"Saved: {out_path} ({os.path.getsize(out_path)//1024}KB)")
