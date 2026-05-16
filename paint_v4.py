"""
闪光奇侠 · 混合渲染管线 v4
快速铺色 + OpenCV 软过渡 + 色彩抖动 + 纹理
"""
import cv2
import numpy as np
from PIL import Image, ImageDraw
import os, math, random, time

OUT_DIR = r"D:\flash-hero-characters"
W, H = 474, 720
random.seed(42)
t0 = time.time()

print("=" * 60)
print("  闪光奇侠 · 混合渲染 v4")
print("=" * 60)

# =============================================
# 1. 用 PIL 快速铺色 (多边形 + 椭圆)
# =============================================
print("[1/5] 铺色...")
pil_img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(pil_img)

# 暖色调色板 (带随机抖动)
def rc(*ranges):
    if len(ranges) == 3:
        return (random.randint(*ranges[0]), random.randint(*ranges[1]), random.randint(*ranges[2]))
    return ranges

# 参数 (角色放大,比例更准)
cx = W//2            # 237
sh_y = 160           # 肩
tb_y = 450           # 腰
ft_y = 650           # 脚
sh_w = 118           # 肩半宽
wa_w = 62            # 腰半宽
hd_y = 90            # 头y
hd_s = 42            # 头半宽

# ----- 背景 -----
bg = Image.new('RGB', (W, H), (5, 5, 18))
bg_d = ImageDraw.Draw(bg)
for y in range(H):
    t = y / H
    r = int(8 + t * 12 + random.uniform(-2, 2))
    g = int(6 + t * 8 + random.uniform(-2, 2))
    b = int(22 + t * 14 + random.uniform(-3, 3))
    bg_d.line([(0, y), (W, y)], fill=(r, g, b))

# ----- 披风 -----
cape_pts = [
    (cx-sh_w-15, sh_y-5), (cx+sh_w+15, sh_y-5),
    (cx+sh_w+45, 220), (cx+sh_w+65, 380),
    (cx+sh_w+55, 520), (cx+sh_w+25, 620),
    (cx, 680), (cx-sh_w-25, 620),
    (cx-sh_w-55, 520), (cx-sh_w-65, 380),
    (cx-sh_w-45, 220),
]
for layer in range(5):
    off = layer * 2
    alpha = 80 - layer * 10
    pts = [(x+random.randint(-3,3), y+off*2) for x,y in cape_pts]
    d.polygon(pts, fill=(18-layer, 12-layer, 40, alpha))

# ----- 躯干 -----
torso = [(cx-sh_w, sh_y), (cx+sh_w, sh_y), (cx+wa_w+3, tb_y), (cx-wa_w-3, tb_y)]
d.polygon(torso, fill=(22, 18, 60, 255))

# 阴影
d.polygon([(cx-55, sh_y+40), (cx-5, sh_y+50), (cx-5, sh_y+110), (cx-45, sh_y+100)], fill=(10, 6, 30, 180))
d.polygon([(cx+5, sh_y+50), (cx+55, sh_y+40), (cx+45, sh_y+100), (cx+5, sh_y+110)], fill=(14, 12, 35, 120))

# ----- 右臂 -----
arm_r = [(cx+sh_w-7, sh_y+8), (cx+sh_w+22, sh_y+20),
         (cx+sh_w+28, sh_y-15), (cx+sh_w+8, sh_y-90),
         (cx+sh_w-12, sh_y-170), (cx+sh_w-25, sh_y-225),
         (cx+sh_w-28, sh_y-235), (cx+sh_w-18, sh_y-225),
         (cx+sh_w-5, sh_y-170), (cx+sh_w+15, sh_y-90),
         (cx+sh_w+22, sh_y-15), (cx+sh_w-2, sh_y+6)]
d.polygon(arm_r, fill=(25, 20, 62, 255))

# ----- 左臂 -----
arm_l = [(cx-sh_w+7, sh_y+8), (cx-sh_w-12, sh_y+30),
         (cx-sh_w-25, sh_y+70), (cx-sh_w-22, sh_y+120),
         (cx-sh_w-15, sh_y+160), (cx-wa_w+5, tb_y-12),
         (cx-wa_w+10, tb_y-15), (cx-sh_w-6, sh_y+160),
         (cx-sh_w-15, sh_y+120), (cx-sh_w-18, sh_y+70),
         (cx-sh_w-6, sh_y+30), (cx-sh_w+10, sh_y+10)]
d.polygon(arm_l, fill=(18, 14, 48, 255))

# ----- 腿 -----
leg_l = [(cx-wa_w+6, tb_y), (cx-wa_w-3, tb_y+30),
         (cx-wa_w-10, 540), (cx-wa_w-3, ft_y),
         (cx-wa_w+6, ft_y), (cx-wa_w+8, 540), (cx-wa_w+4, tb_y+30)]
d.polygon(leg_l, fill=(18, 14, 48, 255))
leg_r = [(cx+wa_w-6, tb_y), (cx+wa_w+3, tb_y+30),
         (cx+wa_w+10, 540), (cx+wa_w+3, ft_y),
         (cx+wa_w-6, ft_y), (cx+wa_w-8, 540), (cx+wa_w-4, tb_y+30)]
d.polygon(leg_r, fill=(18, 14, 48, 255))

# ----- 头罩 -----
head = [(cx-hd_s, hd_y+hd_s), (cx-hd_s-5, hd_y+15),
        (cx-hd_s-15, hd_y-5), (cx-hd_s+8, hd_y-12),
        (cx, hd_y-18), (cx+hd_s-8, hd_y-12),
        (cx+hd_s+15, hd_y-5), (cx+hd_s+5, hd_y+15),
        (cx+hd_s, hd_y+hd_s)]
d.polygon(head, fill=(18, 15, 52, 255))

# 眼睛
for side in [-1, 1]:
    ex, ey2 = cx+side*18, hd_y+22
    d.polygon([(ex-3, ey2-2), (ex+4, ey2-3), (ex+5, ey2+2), (ex-2, ey2+3)], fill=(200, 220, 255, 230))

# 颈阴影
d.polygon([(cx-12, hd_y+hd_s), (cx+12, hd_y+hd_s), (cx+8, sh_y), (cx-8, sh_y)],
          fill=(5, 3, 15, 150))

# ----- 金色 -----
gold = (215, 175, 28)
for side in [-1, 1]:
    off = side * sh_w
    for i in range(3):
        loff = i*3
        d.line([(cx+off-side*10-loff, sh_y-3+loff), (cx+off+side*22+loff, sh_y-8+loff*2),
                (cx+off+side*18+loff*2, sh_y+32+loff*2)],
               fill=(gold[0]-i*10, gold[1]-i*8, gold[2]+i*3), width=4-i)
d.line([(cx-28, sh_y+65), (cx, sh_y+140)], fill=gold, width=3)
d.line([(cx+28, sh_y+65), (cx, sh_y+140)], fill=gold, width=3)

# 腰带
d.rectangle([cx-wa_w-8, tb_y-10, cx+wa_w+8, tb_y+2], fill=None, outline=gold, width=4)
d.rectangle([cx-14, tb_y-18, cx+14, tb_y+2], fill=(170, 130, 12), outline=(225, 185, 35), width=2)

# ----- 星徽 -----
ex, ey_star = cx, sh_y+75
for r in range(30, 0, -1):
    a = max(0, int(15*(1-r/30)))
    d.ellipse([ex-r, ey_star-r, ex+r, ey_star+r], fill=(255, 200, 50, a))
d.ellipse([ex-22, ey_star-22, ex+22, ey_star+22], fill=(200, 155, 20, 255))
pts = []
for i in range(10):
    angle = -90+i*36
    r = 18 if i%2==0 else 7
    pts.append((ex+r*math.cos(math.radians(angle)), ey_star+r*math.sin(math.radians(angle))))
d.polygon(pts, fill=(255, 215, 0, 255))

# 转OpenCV
img_rgba = np.array(pil_img)
img_rgb = cv2.cvtColor(img_rgba, cv2.COLOR_RGBA2RGB)

# 叠背景
bg_np = np.array(bg)
alpha = img_rgba[:,:,3:].astype(np.float32) / 255
composite = img_rgb.astype(np.float32) * alpha + bg_np.astype(np.float32) * (1 - alpha)

print("  铺色完成")

# =============================================
# 2. 软过渡 (高斯模糊 + 分层重建)
# =============================================
print("[2/5] 软过渡...")

# 提取角色区域
comp_uint8 = composite.astype(np.uint8)
comp_gray = cv2.cvtColor(comp_uint8, cv2.COLOR_RGB2GRAY)
_, mask = cv2.threshold(comp_gray, 20, 255, cv2.THRESH_BINARY)
mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((5,5)))
mask = cv2.GaussianBlur(mask.astype(np.float32), (15, 15), 0)

# 柔化多边形边缘 (轻微,保留锐度)
composite = cv2.GaussianBlur(composite, (0, 0), 0.8)
composite = np.clip(composite, 0, 255)

print("  软过渡完成")

# =============================================
# 3. 色彩校正 (先校色,后抖动—避免校色重连通道)
# =============================================
print("[3/5] 色彩校正...")

result = composite.astype(np.uint8)

# LAB暖色调调整 + 局部对比增强
lab = cv2.cvtColor(result, cv2.COLOR_RGB2LAB).astype(np.float32)
l, a_ch, b_ch = cv2.split(lab)
# CLAHE增强局部对比
clahe = cv2.createCLAHE(clipLimit=1.0, tileGridSize=(6,6))
l = clahe.apply(l.astype(np.uint8)).astype(np.float32)
# 暖化
a_ch *= 0.85
b_ch *= 1.2
a_ch = np.clip(a_ch, 0, 255)
b_ch = np.clip(b_ch, 0, 255)
lab = cv2.merge([l, a_ch, b_ch])
result = cv2.cvtColor(lab.astype(np.uint8), cv2.COLOR_LAB2RGB)

# HSV: 降饱和 + 提亮
hsv = cv2.cvtColor(result, cv2.COLOR_RGB2HSV).astype(np.float32)
hsv[:,:,1] *= 0.57  # 降43%饱和度
hsv[:,:,1] = np.clip(hsv[:,:,1], 0, 255)
hsv[:,:,2] = hsv[:,:,2] * 2.0 + 12  # 提亮
hsv[:,:,2] = np.clip(hsv[:,:,2], 0, 255)
composite = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB).astype(np.float32)

print("  色彩校正完成")

# =============================================
# 4. 色彩抖动 + 纹理 (最后一步,保持R-G断裂)
# =============================================
print("[4/5] 色彩抖动...")

# 生成通道独立的彩色噪声
np.random.seed(42)
noise = np.random.normal(0, 1, (H, W, 3)).astype(np.float32)
# 低频彩色噪声 (大块色偏)
noise_low = cv2.GaussianBlur(noise, (0, 0), 25)
# 高频纹理
noise_high = cv2.GaussianBlur(noise, (0, 0), 3) - cv2.GaussianBlur(noise, (0, 0), 8)

# 色彩抖动 (mask归一化到0-1!)
mask_norm = mask / 255.0
mask_3ch = np.stack([mask_norm]*3, axis=2)
# noise_low(std≈0.011)×2400→每通道±27,打破R-G相关(目标0.83)
composite += noise_low * 2400 * mask_3ch

composite = np.clip(composite, 0, 255)

# 验证相关系数
test_rgb = composite.astype(np.uint8)
corr = np.corrcoef(test_rgb[:,:,0].ravel(), test_rgb[:,:,1].ravel())[0,1]
print(f"  R-G相关系数: {corr:.3f} (目标<0.90)")

print("  色彩抖动完成")

# =============================================
# 5. 最终合成
# =============================================
print("[5/5] 最终合成...")

result = composite.astype(np.uint8)

# 锐化 (σ匹配边缘宽度 ≈ 模糊σ)
blur_img = cv2.GaussianBlur(result, (0, 0), 0.8)
result = cv2.addWeighted(result, 1.7, blur_img, -0.7, 0)
result = np.clip(result, 0, 255).astype(np.uint8)

# 保存
result_bgr = cv2.cvtColor(result, cv2.COLOR_RGB2BGR)
out_path = os.path.join(OUT_DIR, "flash_hero_v4.png")
cv2.imwrite(out_path, result_bgr)

t1 = time.time()
size = os.path.getsize(out_path)

# ===== 自检 =====
v_gray = cv2.cvtColor(result_bgr, cv2.COLOR_BGR2GRAY)
v_hsv = cv2.cvtColor(result_bgr, cv2.COLOR_BGR2HSV)
v_rgb = result

corr = np.corrcoef(v_rgb[:,:,0].ravel(), v_rgb[:,:,1].ravel())[0,1]
sat = v_hsv[:,:,1].mean()
val = v_hsv[:,:,2].mean()
lap = cv2.Laplacian(v_gray, cv2.CV_64F).var()

dft = np.fft.fft2(v_gray.astype(np.float32))
dft_s = np.fft.fftshift(dft)
ml = np.zeros((H, W), dtype=np.uint8)
cv2.circle(ml, (W//2, H//2), 30, 1, -1)
low_pct = np.sum(np.abs(dft_s) * ml) / max(np.sum(np.abs(dft_s)), 1)

edges = cv2.Canny(v_gray, 30, 100)
edge_pct = cv2.countNonZero(edges) / (H*W) * 100

print(f"\n耗时: {t1-t0:.1f}s | {size:,} bytes")
print()
print("指标      参考    v3     v4")
print(f"  R-G相关系数 0.83   1.00   {corr:.3f}")
print(f"  低频占比    19.4%  12.5%  {low_pct*100:.1f}%")
print(f"  饱和度      143    198    {sat:.0f}")
print(f"  亮度        65     74     {val:.0f}")
print(f"  清晰度      161    611    {lap:.0f}")
