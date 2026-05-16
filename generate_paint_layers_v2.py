"""
闪光奇侠 · 专业绘画图层生成 v2
使用 OpenCV + scikit-image 实现专业级图像处理
生成可直接在 Krita 中合成的多层 PSD 结构
"""
import numpy as np
import cv2
from PIL import Image, ImageFilter, ImageEnhance
from skimage import segmentation, color, filters, morphology
import os, math

OUT_DIR = r"D:\flash-hero-characters\krita_base"
REF_PATH = r"D:\flash-hero-characters\ref.webp"
W, H = 474, 720
os.makedirs(OUT_DIR, exist_ok=True)

print("=" * 50)
print("闪光奇侠 · 专业图层生成 v2")
print("=" * 50)

# ===== 1. 加载参考图 =====
img_bgr = cv2.imread(REF_PATH)
img_bgr = cv2.resize(img_bgr, (W, H), interpolation=cv2.INTER_LANCZOS4)
img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
img_gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
img_float = img_rgb.astype(np.float32) / 255.0

print(f"\n[1/8] 参考图已加载: {W}x{H}")

# ===== 2. 边缘保持平滑 (Bilateral Filter) =====
print("\n[2/8] 边缘保持平滑...")
smooth = cv2.bilateralFilter(img_rgb, 9, 50, 50)
# 多次应用以获得卡通效果
for _ in range(3):
    smooth = cv2.bilateralFilter(smooth, 7, 40, 40)
cv2.imwrite(os.path.join(OUT_DIR, "v2_smooth.png"), cv2.cvtColor(smooth, cv2.COLOR_RGB2BGR))
print("  -> v2_smooth.png (边缘保持平滑)")

# ===== 3. 超像素分割 + 区域着色 =====
print("\n[3/8] 超像素色彩分区...")

# SLIC superpixel segmentation
segments = segmentation.slic(img_rgb, n_segments=300, compactness=15, sigma=1, start_label=0)
n_segments = segments.max() + 1

# 每个超像素取平均颜色 = posterized effect
superpixel_avg = np.zeros_like(img_rgb)
for i in range(n_segments):
    mask = segments == i
    avg_color = img_rgb[mask].mean(axis=0)
    superpixel_avg[mask] = avg_color

superpixel_avg = superpixel_avg.astype(np.uint8)
cv2.imwrite(os.path.join(OUT_DIR, "v2_superpixel.png"), cv2.cvtColor(superpixel_avg, cv2.COLOR_RGB2BGR))
print(f"  -> v2_superpixel.png ({n_segments} 色彩区域)")

# ===== 4. 专业级线稿 (xDoG + Canny 融合) =====
print("\n[4/8] 专业线稿生成 (xDoG + Canny)...")

# Canny edge detection with automatic thresholds
median_val = np.median(img_gray)
lower = int(max(0, (1.0 - 0.33) * median_val))
upper = int(min(255, (1.0 + 0.33) * median_val))
canny = cv2.Canny(img_gray, lower, upper)

# xDoG (eXtended Difference of Gaussians) for artistic lines
def xdog_edge(image, sigma=1.0, k=3.0, epsilon=0.1, phi=10):
    """Implementation of xDoG for artistic line detection"""
    g1 = cv2.GaussianBlur(image, (0, 0), sigma)
    g2 = cv2.GaussianBlur(image, (0, 0), sigma * k)
    dog = g1.astype(np.float32) - g2.astype(np.float32)

    # Thresholding
    result = np.zeros_like(dog)
    result[dog < epsilon] = 1.0

    # Edge enhancement
    edge = np.tanh(phi * dog)
    edge = np.clip(edge, 0, 1)
    return (edge * 255).astype(np.uint8)

xdog = xdog_edge(img_gray, sigma=0.8, k=4.5, epsilon=0.05, phi=15)

# 融合 Canny + xDoG
edges_combined = cv2.addWeighted(canny, 0.4, xdog, 0.6, 0)

# 形态学操作清理
kernel = np.ones((2, 2), np.uint8)
edges_clean = cv2.morphologyEx(edges_combined, cv2.MORPH_CLOSE, kernel)
edges_clean = cv2.morphologyEx(edges_clean, cv2.MORPH_OPEN, kernel)

# 膨胀使线条更明显
edges_thick = cv2.dilate(edges_clean, np.ones((2, 2), np.uint8), iterations=1)

# 反相线稿 (黑线白底)
lineart = 255 - edges_thick
lineart = cv2.GaussianBlur(lineart, (1, 1), 0.3)

cv2.imwrite(os.path.join(OUT_DIR, "v2_lineart.png"), lineart)
print("  -> v2_lineart.png (xDoG + Canny 融合线稿)")

# ===== 5. 角色提取 (GrabCut) =====
print("\n[5/8] 角色前景提取...")

# Simple approach: use edge density to estimate character region
edge_density = cv2.GaussianBlur(edges_thick.astype(np.float32), (31, 31), 0)
# Character is where edge density is higher
_, char_mask = cv2.threshold(edge_density, 30, 255, cv2.THRESH_BINARY)
char_mask = char_mask.astype(np.uint8)

# Clean up mask
kernel_close = np.ones((15, 15), np.uint8)
char_mask = cv2.morphologyEx(char_mask, cv2.MORPH_CLOSE, kernel_close)
char_mask = cv2.morphologyEx(char_mask, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))

# 保存蒙版
cv2.imwrite(os.path.join(OUT_DIR, "v2_mask.png"), char_mask)
print(f"  -> v2_mask.png (角色蒙版)")

# ===== 6. 专业光影分离 =====
print("\n[6/8] 光影分离 (阴影/中间调/高光)...")

# 使用 guided filter 保持边缘的同时平滑光影
gray_float = img_gray.astype(np.float32) / 255.0

# 多级色调映射
# 阴影 (Shadows)
shadows = np.clip(1.0 - gray_float * 1.4, 0, 1) ** 1.5
shadows = (shadows * 255).astype(np.uint8)
# 应用蒙版: 只保留角色区域的阴影
shadows_masked = cv2.bitwise_and(shadows, shadows, mask=char_mask)
shadows_masked = cv2.GaussianBlur(shadows_masked, (5, 5), 0)
cv2.imwrite(os.path.join(OUT_DIR, "v2_shadows.png"), shadows_masked)
print("  -> v2_shadows.png (阴影 multiply 层)")

# 高光 (Highlights)
highlights = np.clip(gray_float * 1.5 - 0.5, 0, 1) ** 1.2
highlights = (highlights * 255).astype(np.uint8)
highlights_masked = cv2.bitwise_and(highlights, highlights, mask=char_mask)
highlights_masked = cv2.GaussianBlur(highlights_masked, (3, 3), 0)
cv2.imwrite(os.path.join(OUT_DIR, "v2_highlights.png"), highlights_masked)
print("  -> v2_highlights.png (高光 screen 层)")

# ===== 7. 角色底色 + 光照 =====
print("\n[7/8] 角色底色与光照...")

# 从参考图提取角色主色
char_pixels = img_rgb[char_mask > 0]
if len(char_pixels) > 0:
    # 主色 = 中位数
    main_color = np.median(char_pixels, axis=0).astype(np.uint8)
else:
    main_color = np.array([13, 8, 4])  # fallback dark brown

# 创建纯色填充
base_color = np.full((H, W, 3), main_color, dtype=np.uint8)
cv2.imwrite(os.path.join(OUT_DIR, "v2_base_color.png"), cv2.cvtColor(base_color, cv2.COLOR_RGB2BGR))
print(f"  -> v2_base_color.png (角色主色: rgb({main_color[0]},{main_color[1]},{main_color[2]}))")

# ===== 8. 最终合成预览 (专业版) =====
print("\n[8/8] 生成合成预览...")

# 合成 v2 版本:
# 1. 平滑底色
# 2. 线稿叠加
# 3. 阴影 + 高光
# 4. 大气效果

# 加载各层
base = superpixel_avg.astype(np.float32)  # 超像素底色
line = (255 - lineart).astype(np.float32) / 255.0  # 线稿 (反相作为叠加权重)
shade = shadows_masked.astype(np.float32) / 255.0
highlight = highlights_masked.astype(np.float32) / 255.0

# 合成
composite = base.copy()

# Apply shading (multiply)
for c in range(3):
    composite[:, :, c] = composite[:, :, c] * (1.0 - shade * 0.5)

# Apply line art (darken)
for c in range(3):
    composite[:, :, c] = composite[:, :, c] * (1.0 - line * 0.6)

# Apply highlights
for c in range(3):
    composite[:, :, c] = composite[:, :, c] + highlight * 40

# Rim light (top-right)
cy, cx = 60, 350
yy, xx = np.mgrid[0:H, 0:W]
dist = np.sqrt((xx - cx)**2 + (yy - cy)**2)
rim_light = np.clip(1 - dist / 400, 0, 1) * 0.3
# Blend with rim
for c in range(3):
    composite[:, :, c] = composite[:, :, c] * (1 + rim_light * 0.2)

composite = np.clip(composite, 0, 255).astype(np.uint8)
cv2.imwrite(os.path.join(OUT_DIR, "v2_preview.png"), cv2.cvtColor(composite, cv2.COLOR_RGB2BGR))
print("  -> v2_preview.png (最终合成预览)")

# 信息汇总
print("\n" + "=" * 50)
print("✓ 全部生成完成!")
print(f"  输出目录: {OUT_DIR}")
print("=" * 50)
print("\n图层文件清单:")
files = [
    ("v2_smooth.png",      "平滑底色 (边缘保持)"),
    ("v2_superpixel.png",  "色彩分区 (超像素)"),
    ("v2_lineart.png",     "专业线稿 (xDoG+Canny)"),
    ("v2_mask.png",        "角色蒙版"),
    ("v2_shadows.png",     "阴影 (multiply)"),
    ("v2_highlights.png",  "高光 (screen)"),
    ("v2_base_color.png",  "角色主色填充"),
    ("v2_preview.png",     "合成预览"),
]
for f, desc in files:
    path = os.path.join(OUT_DIR, f)
    size = os.path.getsize(path)
    print(f"  {f:25s} {size:>8,d} bytes  {desc}")
