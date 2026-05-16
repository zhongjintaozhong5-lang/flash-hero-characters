"""
闪光奇侠 · 专业色彩迁移 + 姿态变换
基于参考图的渲染质量，改造为闪光侠
"""
import cv2
import numpy as np
from scipy import interpolate
from PIL import Image, ImageDraw
import os, math

REF_PATH = r"D:\flash-hero-characters\ref.webp"
OUT_DIR = r"D:\flash-hero-characters"
W, H = 474, 720

print("=" * 60)
print("  闪光奇侠 · 专业色彩迁移引擎")
print("=" * 60)

img = cv2.imread(REF_PATH)
img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
img_hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
img_lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
h, w = img.shape[:2]

# =============================================
# STEP 1: 色彩迁移 — 暗黑→闪光侠配色
# =============================================
print("\n[1/5] 色彩迁移 (暗黑→闪光侠)...")

# 闪光侠目标调色板 — 按亮度分段映射
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
# 使用向量化计算
gray_norm = gray / 255.0  # 0~1

# 定义亮度断点和对应的RGB值 (OpenCV BGR格式)
brightness_bins = [0.0, 0.15, 0.35, 0.55, 0.75, 1.0]
color_map = np.array([
    [8, 8, 30],     # 极暗 → 深蓝黑  (BGR)
    [20, 18, 50],   # 暗部 → 深蓝
    [40, 35, 80],   # 中间调 → 海军蓝
    [100, 90, 65],  # 亮部 → 金褐
    [220, 200, 50], # 高光 → 金色
], dtype=np.float32)

# 线性插值映射
result_bgr = np.zeros((h, w, 3), dtype=np.float32)
for i in range(3):
    result_bgr[:, :, i] = np.interp(
        gray_norm,
        brightness_bins[:-1],
        color_map[:, i]
    )

result_bgr = np.clip(result_bgr, 0, 255).astype(np.uint8)

# 与原图纹理混合: 保留原始细节纹理但替换颜色
gray_3ch = cv2.cvtColor(gray.astype(np.uint8), cv2.COLOR_GRAY2BGR)
result_textured = cv2.addWeighted(
    result_bgr, 0.7,
    cv2.cvtColor(
        cv2.equalizeHist(gray.astype(np.uint8)), cv2.COLOR_GRAY2BGR
    ), 0.3, 0
)

# 更自然的混合: LAB空间中保留原图L通道
lab_result = cv2.cvtColor(result_textured, cv2.COLOR_BGR2LAB).astype(np.float32)
lab_orig_l = img_lab[:, :, 0].astype(np.float32)
lab_result[:, :, 0] = lab_orig_l * 0.6 + lab_result[:, :, 0] * 0.4
lab_result = np.clip(lab_result, 0, 255).astype(np.uint8)
result_natural = cv2.cvtColor(lab_result, cv2.COLOR_LAB2BGR)

# 增强饱和度和对比度
hsv = cv2.cvtColor(result_natural, cv2.COLOR_BGR2HSV)
hsv[:, :, 1] = np.clip(hsv[:, :, 1] * 1.3, 0, 255).astype(np.uint8)
hsv[:, :, 2] = cv2.equalizeHist(hsv[:, :, 2])
result_final = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)

cv2.imwrite(os.path.join(OUT_DIR, "flash_hero_step1_color.png"), result_final)
print("  -> flash_hero_step1_color.png (色彩迁移完成)")

# =============================================
# STEP 2: 姿态变换 (Thin-Plate Spline Warp)
# =============================================
print("\n[2/5] 姿态变换 (动态姿势调整)...")

# 定义控制点: 原图 → 目标位置
src_pts = np.array([
    [ 60,  60], [414,  60], [ 60, 660], [414, 660],  # 四角
    [237,  88],  # 头顶
    [237, 165],  # 脸中心
    [237, 200],  # 下巴
    [155, 215], [319, 215],  # 肩膀
    [160, 270], [314, 270],  # 上臂
    [150, 440], [324, 440],  # 肘部
    [165, 540], [309, 540],  # 手
    [197, 542], [277, 542],  # 大腿根
    [192, 620], [282, 620],  # 膝盖
    [200, 690], [274, 690],  # 脚
    [237, 360],  # 胸部
    [237, 480],  # 腹部
    [237, 530],  # 腰带
])

# 目标点: 让姿势更有动态感 - 稍微侧身 + 右臂抬起
dst_pts = np.array([
    [ 60,  60], [414,  60], [ 60, 660], [414, 660],
    [232,  85],  # 头顶略左偏
    [235, 162],  # 脸略左
    [235, 198],
    [150, 212], [325, 212],  # 右肩略高
    [155, 265], [320, 260],  # 右臂略抬
    [148, 435], [330, 420],  # 右肘抬起 (闪电蓄力姿势)
    [162, 535], [318, 510],  # 右拳举高
    [195, 545], [280, 540],  # 大腿略调整
    [188, 625], [288, 615],  # 右腿前迈
    [195, 695], [285, 685],  # 右脚前
    [235, 358],  # 胸部
    [235, 478],
    [235, 530],
])

# TPS 插值: 用 scipy 的 RBFInterpolator
# 构建从 dst→src 的映射（即目标像素在原图中的位置）
src_xy = src_pts.astype(np.float32)
dst_xy = dst_pts.astype(np.float32)

# RBF 插值: 从目标坐标映射到源坐标
rbf_x = interpolate.RBFInterpolator(dst_xy, src_xy[:, 0], kernel='thin_plate_spline',
                                      smoothing=0.5, epsilon=1.0)
rbf_y = interpolate.RBFInterpolator(dst_xy, src_xy[:, 1], kernel='thin_plate_spline',
                                      smoothing=0.5, epsilon=1.0)

# 对整个像素网格采样
grid_y, grid_x = np.mgrid[0:h, 0:w]
grid_pts = np.column_stack([grid_x.ravel(), grid_y.ravel()])

map_x = rbf_x(grid_pts).reshape(h, w).astype(np.float32)
map_y = rbf_y(grid_pts).reshape(h, w).astype(np.float32)

# clamp 到图像范围内
map_x = np.clip(map_x, 0, w - 1)
map_y = np.clip(map_y, 0, h - 1)

warped = cv2.remap(result_final, map_x, map_y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
warped_orig = cv2.remap(img, map_x, map_y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

cv2.imwrite(os.path.join(OUT_DIR, "flash_hero_step2_pose.png"), warped)
print("  -> flash_hero_step2_pose.png (姿态变换完成)")

# =============================================
# STEP 3: 添加闪电星徽
# =============================================
print("\n[3/5] 添加闪电星徽...")

# 创建一个新图层绘制标志
emblem_layer = np.zeros((H, W, 3), dtype=np.uint8)

# 闪电星徽位置 (胸部)
cx, cy = 235, 360
size = 28

def draw_lightning_star(draw, cx, cy, size, color):
    """画五角星+闪电结合体"""
    # 外星星
    outer_r = size
    inner_r = size * 0.4
    points = []
    for i in range(5):
        angle = -90 + i * 72
        outer_x = cx + outer_r * math.cos(math.radians(angle))
        outer_y = cy + outer_r * math.sin(math.radians(angle))
        points.append((outer_x, outer_y))
        angle2 = -90 + i * 72 + 36
        inner_x = cx + inner_r * math.cos(math.radians(angle2))
        inner_y = cy + inner_r * math.sin(math.radians(angle2))
        points.append((inner_x, inner_y))
    draw.polygon(points, fill=color)

    # 闪电从星中心向上延伸
    flash_pts = [
        (cx - 4, cy - 8),
        (cx + 6, cy - 4),
        (cx + 2, cy + 4),
        (cx + 12, cy + 8),
        (cx - 2, cy + 14),
        (cx + 2, cy + 6),
        (cx - 6, cy + 2),
    ]
    draw.polygon(flash_pts, fill=color)

# PIL绘制标志
pil_img = Image.fromarray(cv2.cvtColor(warped, cv2.COLOR_BGR2RGB))
draw = ImageDraw.Draw(pil_img)

# 发光外圈
for r in range(8, 0, -1):
    alpha = int(30 / (8 - r + 1))
    glow_color = (255, 180 + r * 5, 20 + r * 10, alpha)
    draw.ellipse([cx - size - r, cy - size - r, cx + size + r, cy + size + r],
                 fill=(255, 200, 50, alpha))

# 金底
draw.ellipse([cx - size, cy - size, cx + size, cy + size], fill=(200, 140, 0))

# 标志
star_color = (255, 215, 0)
outer_r = size
inner_r = size * 0.4
points = []
for i in range(5):
    angle = -90 + i * 72
    outer_x = cx + outer_r * math.cos(math.radians(angle))
    outer_y = cy + outer_r * math.sin(math.radians(angle))
    points.append((outer_x, outer_y))
    angle2 = -90 + i * 72 + 36
    inner_x = cx + inner_r * math.cos(math.radians(angle2))
    inner_y = cy + inner_r * math.sin(math.radians(angle2))
    points.append((inner_x, inner_y))
draw.polygon(points, fill=(255, 215, 0))

# 闪电
flash_pts = [
    (cx - 5, cy - 10),
    (cx + 7, cy - 5),
    (cx + 3, cy + 5),
    (cx + 14, cy + 10),
    (cx - 3, cy + 18),
    (cx + 3, cy + 8),
    (cx - 8, cy + 3),
]
draw.polygon(flash_pts, fill=(255, 230, 60))

# 叠加回原图
result_emblem = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)

cv2.imwrite(os.path.join(OUT_DIR, "flash_hero_step3_emblem.png"), result_emblem)
print("  -> flash_hero_step3_emblem.png (闪电星徽已添加)")

# =============================================
# STEP 4: 精细化 + 光影增强
# =============================================
print("\n[4/5] 光影增强与渲染细化...")

# 分离光影通道做增强
lab_emblem = cv2.cvtColor(result_emblem, cv2.COLOR_BGR2LAB)
l_channel = lab_emblem[:, :, 0].astype(np.float32)

# 高光增强
clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
l_enhanced = clahe.apply(l_channel.astype(np.uint8))

# 边缘锐化
blur = cv2.GaussianBlur(result_emblem, (0, 0), 1.5)
sharpened = cv2.addWeighted(result_emblem, 1.5, blur, -0.5, 0)

# 轮廓光 (金色边缘光)
gray_warp = cv2.cvtColor(warped_orig, cv2.COLOR_BGR2GRAY)
edges = cv2.Canny(gray_warp, 30, 100)
edges_dilated = cv2.dilate(edges, np.ones((3, 3), np.uint8), iterations=1)

# 金色边缘光
rim_color = np.array([0, 180, 255])  # BGR 金色
rim_overlay = np.zeros_like(sharpened)
rim_overlay[edges_dilated > 0] = rim_color

# 融合边缘光
final = cv2.addWeighted(sharpened, 1.0, rim_overlay, 0.3, 0)

# 总体微调对比度
final_lab = cv2.cvtColor(final, cv2.COLOR_BGR2LAB)
final_l = final_lab[:, :, 0]
final_lab[:, :, 0] = cv2.addWeighted(final_l, 1.0, np.zeros_like(final_l), 0, 5)
final = cv2.cvtColor(final_lab, cv2.COLOR_LAB2BGR)

cv2.imwrite(os.path.join(OUT_DIR, "flash_hero_step4_refine.png"), final)
print("  -> flash_hero_step4_refine.png (光影增强完成)")

# =============================================
# STEP 5: 最终合成 + 背景替换
# =============================================
print("\n[5/5] 最终合成...")

# 创建闪光侠专属背景 (渐变夜空)
bg = np.zeros((H, W, 3), dtype=np.uint8)
for y in range(H):
    t = y / H
    r = int(5 + t * 15)
    g = int(5 + t * 10)
    b = int(20 + t * 30)
    cv2.rectangle(bg, (0, y), (W, y), (b, g, r), 1)

# 月光效果 (金色)
moon_center = (350, 80)
for r in range(120, 0, -5):
    alpha = max(0, 30 - (120 - r) // 4)
    cv2.circle(bg, moon_center, r, (50, 180, 255), -1)

# 角色提取 (简单阈值)
gray_final = cv2.cvtColor(final, cv2.COLOR_BGR2GRAY)
_, mask = cv2.threshold(gray_final, 15, 255, cv2.THRESH_BINARY)
mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
mask = cv2.GaussianBlur(mask, (5, 5), 0)
mask_3ch = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR).astype(np.float32) / 255.0

# 合成到新背景
final_composite = (final.astype(np.float32) * mask_3ch +
                   bg.astype(np.float32) * (1 - mask_3ch)).astype(np.uint8)

# 黄金闪电特效 (动态线条)
np.random.seed(42)
for _ in range(12):
    x = np.random.randint(30, W - 30)
    y = np.random.randint(30, H - 30)
    length = np.random.randint(30, 100)
    angle = np.random.uniform(0, 2 * math.pi)
    pts = []
    for i in range(8):
        px = int(x + (length * i / 7) * math.cos(angle) + np.random.randint(-10, 10))
        py = int(y + (length * i / 7) * math.sin(angle) + np.random.randint(-10, 10))
        pts.append((px, py))
    for j in range(len(pts) - 1):
        cv2.line(final_composite, pts[j], pts[j+1], (0, 180, 255), 2)
    cv2.line(final_composite, pts[0], pts[0], (0, 215, 255), 4)

cv2.imwrite(os.path.join(OUT_DIR, "flash_hero_final_v3.png"), final_composite)
print("  -> flash_hero_final_v3.png (最终完成)")

# ===== 进度信息 =====
print("\n" + "=" * 60)
print("  闪光奇侠 FINAL V3 完成!")
print("=" * 60)
files = [
    "flash_hero_step1_color.png",
    "flash_hero_step2_pose.png",
    "flash_hero_step3_emblem.png",
    "flash_hero_step4_refine.png",
    "flash_hero_final_v3.png",
]
for f in files:
    path = os.path.join(OUT_DIR, f)
    if os.path.exists(path):
        size = os.path.getsize(path)
        print(f"  {f:40s} {size:>8,d} bytes")
