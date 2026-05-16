"""
定向修复: R-G相关系数太高 + 低频不足 + 饱和度过高
"""
import cv2
import numpy as np
import os

img = cv2.imread(r"D:\flash-hero-characters\flash_hero_splat.png")
ref = cv2.imread(r"D:\flash-hero-characters\ref.webp")

h, w = img.shape[:2]
img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB).astype(np.float32)

# =============================================
# 修复1: 破坏R-G相关系数 (加入通道独立噪声)
# =============================================
print("[修复1] 破坏R-G相关系数...")

np.random.seed(42)
# 生成通道独立的纹理噪声
noise_r = np.random.normal(0, 12, (h, w)).astype(np.float32)
noise_g = np.random.normal(0, 10, (h, w)).astype(np.float32)
noise_b = np.random.normal(0, 8, (h, w)).astype(np.float32)

# 低频噪声 (大块色偏)
noise_r_low = cv2.GaussianBlur(noise_r, (0, 0), 30)
noise_g_low = cv2.GaussianBlur(noise_g, (0, 0), 30)
noise_b_low = cv2.GaussianBlur(noise_b, (0, 0), 30)

# 叠加通道独立噪声
img_rgb[:,:,0] += noise_r_low * 0.5 + noise_r * 0.3
img_rgb[:,:,1] += noise_g_low * 0.4 + noise_g * 0.2
img_rgb[:,:,2] += noise_b_low * 0.3

corr_before = np.corrcoef(img_rgb[:,:,0].ravel(), img_rgb[:,:,1].ravel())[0,1]
print(f"  R-G相关系数: 1.00 → {corr_before:.3f}")

# =============================================
# 修复2: 增加低频平滑度
# =============================================
print("[修复2] 增加低频平滑...")

# 强模糊获取低频层
low_freq = cv2.GaussianBlur(img_rgb, (0, 0), 15)
# 弱模糊保留细节
high_freq = img_rgb - cv2.GaussianBlur(img_rgb, (0, 0), 3)

# 重建: 更多低频 + 适量细节
blend = low_freq * 0.6 + high_freq * 0.4

# 钳位
blend = np.clip(blend, 0, 255)

# =============================================
# 修复3: 降低饱和度
# =============================================
print("[修复3] 降低饱和度...")

blend_bgr = cv2.cvtColor(blend.astype(np.uint8), cv2.COLOR_RGB2BGR)
hsv = cv2.cvtColor(blend_bgr, cv2.COLOR_BGR2HSV).astype(np.float32)

# 降低饱和度到接近参考值 (143)
hsv[:,:,1] *= 0.72
hsv[:,:,1] = np.clip(hsv[:,:,1], 0, 255)

# 提高亮度以匹配参考
hsv[:,:,2] = hsv[:,:,2] * 1.15 + 5
hsv[:,:,2] = np.clip(hsv[:,:,2], 0, 255)

result = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)

# =============================================
# 后处理: 暖色调 + 柔和
# =============================================
print("[修复4] 暖色调微调...")

lab = cv2.cvtColor(result, cv2.COLOR_BGR2LAB).astype(np.float32)
l, a_ch, b_ch = cv2.split(lab)
# 暖化
b_ch *= 1.15
a_ch *= 0.9
lab = cv2.merge([l, np.clip(a_ch, 0, 255), np.clip(b_ch, 0, 255)])
result = cv2.cvtColor(lab.astype(np.uint8), cv2.COLOR_LAB2BGR)

# 最后一点锐化补偿
blur = cv2.GaussianBlur(result, (0, 0), 0.5)
result = cv2.addWeighted(result, 1.15, blur, -0.15, 0)

# 暗角
cx, cy = w//2, h//2
for r in range(w, 0, -20):
    a = max(0, 12 * (1 - r/(w*0.7)))
    cv2.circle(result, (cx, h//2), r, (0, 0, 0), 1)

cv2.imwrite(os.path.join(r"D:\flash-hero-characters", "flash_hero_fixed.png"), result)

# ===== 验证 =====
v_rgb = cv2.cvtColor(result, cv2.COLOR_BGR2RGB)
v_gray = cv2.cvtColor(result, cv2.COLOR_BGR2GRAY)
v_hsv = cv2.cvtColor(result, cv2.COLOR_BGR2HSV)

# 频谱
dft = np.fft.fft2(v_gray.astype(np.float32))
dft_shift = np.fft.fftshift(dft)
mask_low = np.zeros((h, w), dtype=np.uint8)
cv2.circle(mask_low, (w//2, h//2), 30, 1, -1)
low_pct = np.sum(np.abs(dft_shift) * mask_low) / np.sum(np.abs(dft_shift))

corr = np.corrcoef(v_rgb[:,:,0].ravel(), v_rgb[:,:,1].ravel())[0,1]
sat = v_hsv[:,:,1].mean()
v_bright = v_hsv[:,:,2].mean()

print()
print("=== 修复验证 ===")
print(f"  R-G相关系数: {corr:.2f} (目标0.83)")
print(f"  饱和度: {sat:.0f} (目标143)")
print(f"  低频占比: {low_pct:.1%} (目标19.4%)")
print(f"  亮度: {v_bright:.0f} (目标65)")
print(f"\n文件: flash_hero_fixed.png ({os.path.getsize(os.path.join(r'D:\\flash-hero-characters', 'flash_hero_fixed.png')):,} bytes)")
