"""
改良微信图片
"""
import cv2
import numpy as np
import os

DIR = r"D:\flash-hero-characters"
img = cv2.imread(os.path.join(DIR, "wechat_input.png"))
if img is None:
    print("Cannot read")
    exit(1)

h, w = img.shape[:2]
print(f"输入: {w}x{h}")

# 保持尺寸但处理
rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB).astype(np.float32)

# === 修复1: 降低亮度 + 增加对比度 ===
lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
l, a_ch, b_ch = cv2.split(lab)

# 拉伸L通道对比度 (把集中在高亮的分布拉到全范围)
l_min, l_max = 80, 255
l_clipped = np.clip(l, l_min, l_max)
l_stretched = (l_clipped - l_min) / (l_max - l_min) * 255
# Gamma 压暗
l_stretched = np.power(l_stretched / 255.0, 1.8) * 255

# CLAHE 增加局部对比
clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
l_eq = clahe.apply(l_stretched.astype(np.uint8))

# 暖色调微调
a_ch = a_ch * 0.9
b_ch = b_ch * 1.15

lab = cv2.merge([l_eq.astype(np.float32), np.clip(a_ch, 0, 255), np.clip(b_ch, 0, 255)])
result = cv2.cvtColor(lab.astype(np.uint8), cv2.COLOR_LAB2RGB)

# === 修复2: 饱和度调整 ===
hsv = cv2.cvtColor(result, cv2.COLOR_RGB2HSV).astype(np.float32)
hsv[:,:,1] = np.clip(hsv[:,:,1] * 1.2, 0, 255)
result = cv2.cvtColor(np.clip(hsv, 0, 255).astype(np.uint8), cv2.COLOR_HSV2RGB)

# === 修复3: 降噪 ===
result_f = result.astype(np.float32)
result_f = cv2.GaussianBlur(result_f, (0, 0), 0.5)
result = np.clip(result_f, 0, 255).astype(np.uint8)

# === 修复4: 轻微锐化补偿 ===
blur = cv2.GaussianBlur(result, (0, 0), 0.5)
result = cv2.addWeighted(result, 1.3, blur, -0.3, 0)
result = np.clip(result, 0, 255).astype(np.uint8)

# === 修复5: 暗角 (vignette) 增加氛围 ===
cx, cy = w // 2, h // 2
mask_v = np.zeros((h, w), dtype=np.float32)
cv2.circle(mask_v, (cx, cy), min(cx, cy), 1, -1)
mask_v = cv2.GaussianBlur(mask_v, (0, 0), min(cx, cy) // 2)
mask_v = cv2.GaussianBlur(mask_v, (0, 0), min(cx, cy) // 3)
vignette = np.stack([mask_v]*3, axis=2)
result_f = result.astype(np.float32)
result_f = result_f * (0.85 + 0.15 * vignette)
result = np.clip(result_f, 0, 255).astype(np.uint8)

# 保存
result_bgr = cv2.cvtColor(result, cv2.COLOR_RGB2BGR)
out_path = os.path.join(DIR, "wechat_improved.png")
cv2.imwrite(out_path, result_bgr)

# 验证
v_gray = cv2.cvtColor(result, cv2.COLOR_RGB2GRAY)
v_hsv = cv2.cvtColor(result, cv2.COLOR_RGB2HSV)
v_rgb = result
print(f"\n=== 改良后指标 ===")
print(f"亮度(V): {v_hsv[:,:,2].mean():.0f} (原来212)")
print(f"饱和度(S): {v_hsv[:,:,1].mean():.0f} (原来134)")
print(f"清晰度: {cv2.Laplacian(v_gray, cv2.CV_64F).var():.0f} (原来1205)")
print(f"R-G: {np.corrcoef(v_rgb[:,:,0].ravel(), v_rgb[:,:,1].ravel())[0,1]:.3f}")
print(f"暗部(<40): {(v_hsv[:,:,2] < 40).sum()/(h*w)*100:.0f}% (原来1%)")
print(f"亮部(>150): {(v_hsv[:,:,2] > 150).sum()/(h*w)*100:.0f}% (原来85%)")
print(f"\n输出: {out_path}")
