"""
闪光奇侠 · 赛璐珞+画布 v5
赛璐珞着色 + 画布纹理叠加 + 轮廓光
"""
import cv2
import numpy as np
from PIL import Image, ImageDraw
import os, math, random, time

OUT_DIR = r"D:\flash-hero-characters"
W, H = 474, 720
random.seed(42)
np.random.seed(42)
t0 = time.time()

print("=" * 60)
print("  闪光奇侠 · 赛璐珞 v5")
print("=" * 60)

# =============================================
# 参数
# =============================================
cx = W//2
sh_y = 160
tb_y = 450
ft_y = 650
sh_w = 118
wa_w = 62
hd_y = 90
hd_s = 42

# =============================================
# 1. 铺色 (保留v4的多边形,但改为多重软叠加)
# =============================================
print("[1/5] 铺色...")
pil_img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(pil_img)

# ----- 背景 -----
bg = Image.new('RGB', (W, H), (5, 5, 18))
bg_d = ImageDraw.Draw(bg)
for y in range(H):
    t = y / H
    r = int(8 + t * 12 + random.uniform(-2, 2))
    g = int(6 + t * 8 + random.uniform(-2, 2))
    b = int(22 + t * 14 + random.uniform(-3, 3))
    bg_d.line([(0, y), (W, y)], fill=(r, g, b))

# ----- 披风 (多层半透明) -----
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

# ----- 各部位(直接铺色,后续转为阴影/高光层) -----
torso = [(cx-sh_w, sh_y), (cx+sh_w, sh_y), (cx+wa_w+3, tb_y), (cx-wa_w-3, tb_y)]
d.polygon(torso, fill=(22, 18, 60, 255))

arm_r = [(cx+sh_w-7, sh_y+8), (cx+sh_w+22, sh_y+20),
         (cx+sh_w+28, sh_y-15), (cx+sh_w+8, sh_y-90),
         (cx+sh_w-12, sh_y-170), (cx+sh_w-25, sh_y-225),
         (cx+sh_w-28, sh_y-235), (cx+sh_w-18, sh_y-225),
         (cx+sh_w-5, sh_y-170), (cx+sh_w+15, sh_y-90),
         (cx+sh_w+22, sh_y-15), (cx+sh_w-2, sh_y+6)]
d.polygon(arm_r, fill=(25, 20, 62, 255))

arm_l = [(cx-sh_w+7, sh_y+8), (cx-sh_w-12, sh_y+30),
         (cx-sh_w-25, sh_y+70), (cx-sh_w-22, sh_y+120),
         (cx-sh_w-15, sh_y+160), (cx-wa_w+5, tb_y-12),
         (cx-wa_w+10, tb_y-15), (cx-sh_w-6, sh_y+160),
         (cx-sh_w-15, sh_y+120), (cx-sh_w-18, sh_y+70),
         (cx-sh_w-6, sh_y+30), (cx-sh_w+10, sh_y+10)]
d.polygon(arm_l, fill=(18, 14, 48, 255))

leg_l = [(cx-wa_w+6, tb_y), (cx-wa_w-3, tb_y+30),
         (cx-wa_w-10, 540), (cx-wa_w-3, ft_y),
         (cx-wa_w+6, ft_y), (cx-wa_w+8, 540), (cx-wa_w+4, tb_y+30)]
d.polygon(leg_l, fill=(18, 14, 48, 255))
leg_r = [(cx+wa_w-6, tb_y), (cx+wa_w+3, tb_y+30),
         (cx+wa_w+10, 540), (cx+wa_w+3, ft_y),
         (cx+wa_w-6, ft_y), (cx+wa_w-8, 540), (cx+wa_w-4, tb_y+30)]
d.polygon(leg_r, fill=(18, 14, 48, 255))

head = [(cx-hd_s, hd_y+hd_s), (cx-hd_s-5, hd_y+15),
        (cx-hd_s-15, hd_y-5), (cx-hd_s+8, hd_y-12),
        (cx, hd_y-18), (cx+hd_s-8, hd_y-12),
        (cx+hd_s+15, hd_y-5), (cx+hd_s+5, hd_y+15),
        (cx+hd_s, hd_y+hd_s)]
d.polygon(head, fill=(18, 15, 52, 255))

# 转OpenCV + 叠背景
img_rgba = np.array(pil_img)
img_rgb = cv2.cvtColor(img_rgba, cv2.COLOR_RGBA2RGB)
bg_np = np.array(bg)
alpha = img_rgba[:,:,3:].astype(np.float32) / 255
base = img_rgb.astype(np.float32) * alpha + bg_np.astype(np.float32) * (1 - alpha)

# 角色掩码
comp_gray = cv2.cvtColor(base.astype(np.uint8), cv2.COLOR_RGB2GRAY)
_, char_mask = cv2.threshold(comp_gray, 20, 255, cv2.THRESH_BINARY)
char_mask = cv2.morphologyEx(char_mask, cv2.MORPH_CLOSE, np.ones((5,5)))
char_mask_f = cv2.GaussianBlur(char_mask.astype(np.float32), (7, 7), 0) / 255.0

print("  铺色完成")

# 坐标网格(用于光照计算)
yy, xx = np.meshgrid(np.arange(H), np.arange(W), indexing='ij')

# =============================================
# 2. 赛璐珞阴影 (Multiply层)
# =============================================
print("[2/5] 赛璐珞阴影...")

# 阴影层: 从角色掩码边缘向内渐变
shadow = np.zeros((H, W, 3), dtype=np.float32)
dist = cv2.distanceTransform(char_mask, cv2.DIST_L2, 5)
dist = dist / max(dist.max(), 1)

# 边缘阴影 (环境光遮蔽)
edge_shadow = np.clip(1 - dist * 2, 0, 1) * 0.35
edge_shadow = cv2.GaussianBlur(edge_shadow, (0, 0), 3)

# 底部阴影 (地面反射)
ground_shadow = np.zeros((H, W), dtype=np.float32)
for y in range(H):
    t = max(0, (y - 500) / 150)
    ground_shadow[y, :] = t * 0.3

# 左上光影 (左上暗,右下亮)
light_shadow = np.clip(1 - (xx + yy * 1.5) / (W + H), 0, 1)

# 合成阴影
shadow_mask = np.clip(edge_shadow + ground_shadow + light_shadow * 0.2, 0, 0.6)
shadow_mask = shadow_mask * char_mask_f
shadow_3ch = np.stack([shadow_mask]*3, axis=2)
base = base * (1 - shadow_3ch * 0.5)

# 柔和
base = cv2.GaussianBlur(base, (0, 0), 0.5)

print("  阴影完成")

# =============================================
# 3. 高光 + 轮廓光
# =============================================
print("[3/5] 高光...")

# 高光层: 从左上到右下渐变
highlight = np.clip(1 - ((W-xx) + (H-yy) * 0.8) / (W + H), 0, 1)
highlight = highlight * char_mask_f * 0.2

# 轮廓光: 上边缘亮
rim = np.clip(1 - yy / 120, 0, 1) * np.clip(1 - np.abs(xx - cx) / (cx * 0.75), 0, 1)
rim = rim * char_mask_f * 0.15

# 应用高光
hl_3ch = np.stack([highlight + rim]*3, axis=2)
base += hl_3ch * 60
base = np.clip(base, 0, 255)

print("  高光完成")

# =============================================
# 4. 细节: 金色/星徽/眼睛/画布纹理
# =============================================
print("[4/5] 细节 + 画布纹理...")

result = base.astype(np.uint8)

# 金色
gold = (215, 175, 28)
gold_layer = Image.new('RGB', (W, H), (0, 0, 0))
gold_d = ImageDraw.Draw(gold_layer)
for side in [-1, 1]:
    off = side * sh_w
    for i in range(3):
        loff = i*3
        gold_d.line([(cx+off-side*10-loff, sh_y-3+loff),
                     (cx+off+side*22+loff, sh_y-8+loff*2),
                     (cx+off+side*18+loff*2, sh_y+32+loff*2)],
                    fill=(gold[0]-i*10, gold[1]-i*8, gold[2]+i*3), width=4-i)
gold_d.line([(cx-28, sh_y+65), (cx, sh_y+140)], fill=gold, width=3)
gold_d.line([(cx+28, sh_y+65), (cx, sh_y+140)], fill=gold, width=3)
gold_d.rectangle([cx-wa_w-8, tb_y-10, cx+wa_w+8, tb_y+2], outline=gold, width=4)
gold_d.rectangle([cx-14, tb_y-18, cx+14, tb_y+2], fill=(170, 130, 12), outline=(225, 185, 35), width=2)

gold_np = np.array(gold_layer).astype(np.float32)
gold_mask = (gold_np.sum(axis=2) > 0).astype(np.float32)
gold_mask = cv2.GaussianBlur(gold_mask, (0, 0), 1)[:,:,None]

# 金色光泽
gold_hsv = cv2.cvtColor(gold_np.astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32)
gold_hsv[:,:,1] *= 1.3
gold_hsv[:,:,2] = np.clip(gold_hsv[:,:,2] * 1.6, 0, 255)
gold_metal = cv2.cvtColor(gold_hsv.astype(np.uint8), cv2.COLOR_HSV2RGB).astype(np.float32)

result_f = result.astype(np.float32)
result_f = result_f * (1 - gold_mask) + gold_metal * gold_mask

# 星徽
star_center = (cx, sh_y+75)
star_img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
star_d = ImageDraw.Draw(star_img)
for r in range(28, 0, -1):
    a = max(0, int(10 * (1 - r/28)))
    star_d.ellipse([star_center[0]-r, star_center[1]-r,
                    star_center[0]+r, star_center[1]+r], fill=(255, 200, 50, a))
star_d.ellipse([star_center[0]-20, star_center[1]-20,
                star_center[0]+20, star_center[1]+20], fill=(200, 155, 20, 255))
pts = []
for i in range(10):
    angle = -90 + i * 36
    r = 16 if i % 2 == 0 else 6
    pts.append((star_center[0] + r*math.cos(math.radians(angle)),
                star_center[1] + r*math.sin(math.radians(angle))))
star_d.polygon(pts, fill=(255, 215, 0, 255))
star_np = np.array(star_img).astype(np.float32)
star_alpha = star_np[:,:,3:4] / 255
result_f = result_f * (1 - star_alpha) + star_np[:,:,:3] * star_alpha

# 眼睛
for side in [-1, 1]:
    ex, ey = cx + side * 18, hd_y + 22
    for r in range(5, 0, -1):
        a = 50 // (6 - r)
        cv2.circle(result_f.astype(np.uint8), (ex, ey), r,
                   (200-r*10, 220-r*5, 255), -1)

# ----- 画布纹理 (Overlay混合,不是Additive!) -----
# 生成水墨/画布纹理
texture = np.random.normal(128, 20, (H, W)).astype(np.float32)
texture = cv2.GaussianBlur(texture, (0, 0), 0.8)
texture = np.clip(texture, 0, 255)

# 角色区域纹理强度
tex_strength = char_mask_f * 0.08

# Overlay混合: f(a,b) = a/255 * (a + 2*b*(255-a)) / 255
# 简化: result = a * (1 + (b-128)/128 * strength)
result_f = result_f.astype(np.float32)
for c in range(3):
    result_f[:,:,c] *= (1 + (texture - 128) / 128 * tex_strength)

result = np.clip(result_f, 0, 255).astype(np.uint8)

print("  细节完成")

# =============================================
# 5. 色彩校正 + 锐化
# =============================================
print("[5/5] 色彩校正...")

# LAB暖色调
lab = cv2.cvtColor(result, cv2.COLOR_RGB2LAB).astype(np.float32)
l, a_ch, b_ch = cv2.split(lab)
# CLAHE
clahe = cv2.createCLAHE(clipLimit=0.8, tileGridSize=(6,6))
l = clahe.apply(l.astype(np.uint8)).astype(np.float32)
a_ch *= 0.85
b_ch *= 1.15
lab = cv2.merge([l, np.clip(a_ch, 0, 255), np.clip(b_ch, 0, 255)])
result = cv2.cvtColor(lab.astype(np.uint8), cv2.COLOR_LAB2RGB)

# HSV微调
hsv = cv2.cvtColor(result, cv2.COLOR_RGB2HSV).astype(np.float32)
hsv[:,:,1] *= 0.60
hsv[:,:,2] = hsv[:,:,2] * 1.3 + 5
result = cv2.cvtColor(np.clip(hsv, 0, 255).astype(np.uint8), cv2.COLOR_HSV2RGB)

# 锐化
blur = cv2.GaussianBlur(result, (0, 0), 0.5)
result = cv2.addWeighted(result, 1.2, blur, -0.2, 0)
result = np.clip(result, 0, 255).astype(np.uint8)

# 保存
result_bgr = cv2.cvtColor(result, cv2.COLOR_RGB2BGR)
out_path = os.path.join(OUT_DIR, "flash_hero_v5.png")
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

print(f"\n耗时: {t1-t0:.1f}s | {size:,} bytes")
print()
print("指标      参考    v4     v5")
print(f"  R-G相关系数 0.83   0.835  {corr:.3f}")
print(f"  低频占比    19.4%  22.5%  {low_pct*100:.1f}%")
print(f"  饱和度      143    142    {sat:.0f}")
print(f"  亮度        65     66     {val:.0f}")
print(f"  清晰度      161    146    {lap:.0f}")
