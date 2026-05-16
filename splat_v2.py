"""
闪光奇侠 · 高斯泼溅 v2
核心改进: 每个笔触带独立随机色彩偏移，模拟颜料混合
"""
import cv2
import numpy as np
import os, math, random, time

OUT_DIR = r"D:\flash-hero-characters"
W, H = 474, 720
random.seed(42)

print("=" * 60)
print("  闪光奇侠 · 高斯泼溅 v2 (色彩抖动)")
print("=" * 60)
t0 = time.time()

def splat(canvas, cy, cx, sx, sy, color, intensity=1.0, rot=0):
    """高斯泼溅，color=(r,g,b)"""
    y, x = np.mgrid[0:H, 0:W]
    if rot:
        theta = np.radians(rot)
        xr = (x - cx)*np.cos(theta) + (y - cy)*np.sin(theta)
        yr = -(x - cx)*np.sin(theta) + (y - cy)*np.cos(theta)
    else:
        xr, yr = x - cx, y - cy
    g = np.exp(-0.5 * ((xr/max(sx,0.5))**2 + (yr/max(sy,0.5))**2))
    for c in range(3):
        canvas[:,:,c] += g * color[c] * intensity

# 颜色: 每个定义是一个范围(min,max) 用于随机抖动
C = {
    'navy_dark':   ((15, 25),  (12, 22),  (42, 58)),
    'navy_mid':    ((35, 50),  (28, 42),  (70, 90)),
    'navy_light':  ((60, 80),  (50, 68),  (100, 125)),
    'warm_dark':   ((15, 25),  (10, 18),  (8, 15)),
    'warm_mid':    ((50, 70),  (38, 52),  (22, 35)),
    'gold':        ((210, 230),(165, 185),(20, 40)),
    'gold_light':  ((240, 255),(200, 225),(45, 70)),
    'sky_top':     ((8, 12),   (6, 10),   (22, 28)),
    'sky_bot':     ((15, 22),  (12, 18),  (30, 40)),
    'moon':        ((245, 255),(200, 220),(120, 145)),
    'eye':         ((190, 210),(215, 230),(245, 255)),
}

def rc(key):
    """从范围中随机取色 (r,g,b)"""
    rng = C[key]
    return (random.randint(*rng[0]), random.randint(*rng[1]), random.randint(*rng[2]))

canvas = np.zeros((H, W, 3), dtype=np.float32)

# =============================================
# 背景 — 分层渐变泼溅
# =============================================
print("[1/5] 背景（分层泼溅）...")
for y in range(H):
    t = y / H
    r = int(8 + t * 12 + random.uniform(-2, 2))
    g = int(7 + t * 8 + random.uniform(-2, 2))
    b = int(24 + t * 12 + random.uniform(-3, 3))
    # 每个像素有微小随机变化
    for x in range(0, W, 8):
        splat(canvas, y, x, 5, 8, (r, g, b), 0.08)

# 月亮 — 大范围散射
for i in range(80):
    angle = random.uniform(0, 2*math.pi)
    dist = random.uniform(0, 200)
    mx = int(W*0.72 + dist*math.cos(angle))
    my = int(60 + dist*math.sin(angle)*0.6)
    r = random.uniform(5, 40)
    c = rc('moon')
    splat(canvas, my, mx, r, r*random.uniform(0.5, 1),
          c, random.uniform(0.01, 0.04))

print("  背景完成")

# =============================================
# 披风 (大量抖动笔触)
# =============================================
print("[2/5] 披风（200+抖动笔触）...")

# 披风底色层
for i in range(200):
    t = random.uniform(0, 1)
    # 沿着披风形状分布
    y = int(180 + t * 550)
    x_sway = math.sin(t * 5 + i * 0.1) * (120 + t * 60)
    x = cx + int(x_sway * (1 if random.random() > 0.3 else -1))
    x = max(10, min(W-10, x))
    r = random.uniform(15, 60)
    # 颜色渐变: 上部暖一点,下部冷
    c = rc('warm_dark') if t < 0.6 else rc('warm_mid')
    if random.random() < 0.3:
        c = rc('warm_mid')
    splat(canvas, y, x, r, r*random.uniform(0.6, 1.4),
          c, random.uniform(0.04, 0.12), random.uniform(0, 360))

# 披风高光
for i in range(60):
    t = random.uniform(0.1, 0.5)
    y = int(200 + t * 300)
    x = cx + int(math.sin(t * 4) * 100)
    splat(canvas, y, x, random.uniform(8, 25), random.uniform(8, 30),
          rc('warm_mid'), random.uniform(0.03, 0.07), random.uniform(0, 360))

print("  披风完成")

# =============================================
# 战衣 (上千随机笔触)
# =============================================
print("[3/5] 战衣（500+抖动笔触）...")

# 身体参数
sh_y, tb_y, ft_y = 150, 450, 650
sh_w, wa_w = 120, 65
hd_y, hd_s = 80, 42

# 躯干
for i in range(300):
    t = random.uniform(0, 1)
    y = int(sh_y + t * (tb_y - sh_y))
    x_w = sh_w - t * (sh_w - wa_w)
    x = cx + random.uniform(-x_w, x_w)
    r = random.uniform(10, 40)
    # 色彩渐变: 上亮下暗
    bright_factor = 1 - t * 0.4
    c = rc('navy_light') if random.random() < bright_factor * 0.3 else \
        rc('navy_mid') if random.random() < 0.5 + bright_factor * 0.2 else \
        rc('navy_dark')
    splat(canvas, int(y), int(x), r, r*random.uniform(0.7, 1.3),
          c, random.uniform(0.05, 0.12), random.uniform(0, 360))

# 胸部高光区
for i in range(50):
    y = sh_y + int(random.triangular(30, 120, 60))
    x = cx + random.uniform(-35, -5)
    splat(canvas, y, int(x), random.uniform(8, 25), random.uniform(12, 30),
          rc('navy_light'), random.uniform(0.04, 0.08), random.uniform(-20, 20))

# 右臂
for i in range(150):
    t = random.uniform(0, 1)
    y = int(sh_y - t * 260)
    x_w = 25 + t * 15
    x = cx + sh_w + random.uniform(-x_w, x_w)
    c = rc('navy_mid') if t > 0.5 else rc('navy_light')
    splat(canvas, y, int(x), random.uniform(8, 22), random.uniform(8, 25),
          c, random.uniform(0.06, 0.12), random.uniform(-20, 20))

# 右臂高光
for i in range(25):
    y = sh_y - int(random.uniform(0, 200))
    x = cx + sh_w + random.uniform(-5, 15)
    splat(canvas, y, int(x), random.uniform(6, 16), random.uniform(8, 20),
          rc('navy_light'), random.uniform(0.04, 0.07), random.uniform(-10, 15))

# 左臂
for i in range(120):
    t = random.uniform(0, 1)
    y = int(sh_y + t * 200)
    x_w = 15 + t * 20
    x = cx - sh_w - random.uniform(-x_w, x_w)
    c = rc('navy_dark') if t > 0.6 else rc('navy_mid')
    splat(canvas, y, int(x), random.uniform(8, 20), random.uniform(8, 22),
          c, random.uniform(0.05, 0.10), random.uniform(-20, 20))

# 腿
for side in [-1, 1]:
    off = side * wa_w
    for i in range(100):
        t = random.uniform(0, 1)
        y = int(tb_y + t * (ft_y - tb_y))
        x = cx + off + random.uniform(-20, 20)
        c = rc('navy_mid') if t < 0.5 else rc('navy_dark')
        splat(canvas, y, int(x), random.uniform(8, 18), random.uniform(10, 22),
              c, random.uniform(0.06, 0.10))

# 头罩
for i in range(100):
    angle = random.uniform(0, 2*math.pi)
    dist = random.uniform(0, hd_s)
    x = cx + int(dist * math.cos(angle))
    y = hd_y + int(dist * math.sin(angle) + hd_s/2)
    c = rc('navy_dark') if y > hd_y + hd_s/2 else rc('navy_mid')
    splat(canvas, y, x, random.uniform(5, 14), random.uniform(5, 14),
          c, random.uniform(0.08, 0.16))

# 头罩高光
for i in range(15):
    splat(canvas, hd_y + random.randint(-5, 15), cx + random.randint(-10, 15),
          random.uniform(6, 14), random.uniform(6, 14),
          rc('navy_light'), 0.06)

# 眼睛
for side in [-1, 1]:
    ex = cx + side * 18
    ey = hd_y + 22
    for i in range(8):
        splat(canvas, ey + random.randint(-2, 2), ex + random.randint(-3, 3),
              3 + random.random()*3, 3 + random.random()*2,
              rc('eye'), 0.15)

print("  战衣完成")

# =============================================
# 金色装甲 (抖色金)
# =============================================
print("[4/5] 金色装甲...")

# 肩甲
for side in [-1, 1]:
    off = side * sh_w
    for i in range(40):
        t = random.uniform(0, 1)
        y = int(sh_y - 5 + t * 45)
        x = int(cx + off + side * (-15 + t * 35) + random.uniform(-5, 5))
        splat(canvas, y, x, random.uniform(3, 10), random.uniform(3, 8),
              rc('gold') if random.random() > 0.3 else rc('gold_light'),
              random.uniform(0.2, 0.5), random.uniform(10, 50))

# 胸甲V
for i in range(40):
    t = random.uniform(0, 1)
    y = int(sh_y + 80 + t * 65)
    x = cx + random.uniform(-1, 1) * (30 - t * 30)
    c = rc('gold_light') if random.random() > 0.4 else rc('gold')
    splat(canvas, y, int(x), random.uniform(2, 5), random.uniform(4, 8),
          c, random.uniform(0.3, 0.6), random.uniform(30, 60))

# 腰带 (泼溅线)
for i in range(60):
    x = cx + random.uniform(-wa_w-5, wa_w+5)
    y = tb_y + random.randint(-8, 0)
    c = rc('gold')
    splat(canvas, y, int(x), 2, 4, c, 0.4)

# 腰带扣
for i in range(10):
    splat(canvas, tb_y-12 + random.randint(-3, 3), cx + random.randint(-12, 12),
          3 + random.random()*8, 3 + random.random()*6,
          rc('gold_light') if i < 3 else rc('gold'),
          random.uniform(0.3, 0.6))

# 腕环
for i in range(10):
    x = cx + sh_w + random.randint(0, 15)
    splat(canvas, sh_y-200, x, 2, 4, rc('gold'), 0.4)
for i in range(10):
    x = cx - sh_w - random.randint(15, 3)
    splat(canvas, sh_y+120, x, 2, 4, rc('gold'), 0.4)

# 靴边
for i in range(10):
    splat(canvas, ft_y + random.randint(0, 4), cx-wa_w + random.randint(-5, 20),
          2, 4, rc('gold'), 0.4)
for i in range(10):
    splat(canvas, ft_y + random.randint(0, 4), cx+wa_w + random.randint(-20, 5),
          2, 4, rc('gold'), 0.4)

print("  金色装甲完成")

# =============================================
# 闪电星徽
# =============================================
print("[5/5] 星徽与光影...")

ex, ey = cx, sh_y + 80

# 超大范围发光
for i in range(300):
    dist = random.uniform(0, 50)
    angle = random.uniform(0, 2*math.pi)
    x = ex + int(dist * math.cos(angle))
    y = ey + int(dist * math.sin(angle))
    alpha = max(0, 0.12 * (1 - dist/50))
    splat(canvas, y, x, random.uniform(2, 8), random.uniform(2, 8),
          (255, 200, 50), alpha)

# 金色底座
for i in range(30):
    r = random.uniform(15, 22)
    angle = random.uniform(0, 2*math.pi)
    x = ex + int(r * math.cos(angle))
    y = ey + int(r * math.sin(angle))
    c = rc('gold') if random.random() > 0.3 else rc('gold_light')
    splat(canvas, y, x, random.uniform(3, 8), random.uniform(3, 8),
          c, 0.3)

# 星星
for i in range(5):
    angle = math.radians(-90 + i * 72)
    for j in range(8):
        t = j / 7
        r = 20 * (1 - t * 0.6)
        px = ex + r * math.cos(angle) + random.uniform(-2, 2)
        py = ey + r * math.sin(angle) + random.uniform(-2, 2)
        splat(canvas, int(py), int(px), 2 + random.random()*2, 2 + random.random()*2,
              rc('gold_light'), random.uniform(0.3, 0.6))

# ===== 光影特效 =====
# 金色轮廓光
for y_off in range(-200, -40, 4):
    y = sh_y + y_off
    x = cx + sh_w + int(y_off * 0.3) + random.randint(-3, 3)
    splat(canvas, y, x, 3, 5, (255, 200, 50),
          random.uniform(0.02, 0.04), 30)

# 头轮廓
for y_off in range(0, 40, 3):
    y = hd_y + y_off + random.randint(-1, 1)
    x = cx + hd_s + 3
    splat(canvas, y, x, 2, 5, (255, 200, 50),
          random.uniform(0.02, 0.04), 10)

# 肩轮廓
for x_off in range(0, 25, 2):
    x = cx + sh_w + x_off + random.randint(-1, 1)
    y = sh_y + int(x_off * 0.5)
    splat(canvas, y, x, 2, 4, (255, 200, 50),
          random.uniform(0.02, 0.04), -20)

# 闪电
random.seed(12345)
def add_bolt(can, x1, y1, x2, y2, col, w, seg=10, jit=12):
    pts = [(x1, y1)]
    for i in range(1, seg):
        t = i / seg
        pts.append((x1 + (x2-x1)*t + random.randint(-jit, jit),
                     y1 + (y2-y1)*t + random.randint(-jit, jit)))
    pts.append((x2, y2))
    for i in range(len(pts)-1):
        mx, my = (pts[i][0]+pts[i+1][0])//2, (pts[i][1]+pts[i+1][1])//2
        d = math.dist(pts[i], pts[i+1])
        rot = math.degrees(math.atan2(pts[i+1][1]-pts[i][1], pts[i+1][0]-pts[i][0]))
        splat(can, my, mx, w*3, d//2, (255, 200, 50, 0), 0.03, rot)
        splat(can, my, mx, w, d//2, col, 0.35, rot)

bx, by = cx + sh_w - 15, sh_y - 225
add_bolt(canvas, bx, by, bx+50, by-130, (255, 230, 80), 3, 12, 18)
add_bolt(canvas, bx, by, bx+120, by-60, (255, 210, 50), 2, 8, 14)
add_bolt(canvas, bx, by, bx-30, by-180, (255, 210, 50), 2, 8, 16)
add_bolt(canvas, 60, 180, 110, 70, (200, 180, 100), 1, 6, 8)
add_bolt(canvas, W-90, 220, W-60, 100, (200, 180, 100), 1, 6, 8)

# 暗角
for i in range(200):
    t = random.uniform(0.5, 1)
    r = t * 300
    angle = random.uniform(0, 2*math.pi)
    x = cx + int(r * math.cos(angle))
    y = H//2 + int(r * math.sin(angle) * 0.7)
    if 0 <= x < W and 0 <= y < H:
        splat(canvas, y, x, 30, 30, (0, 0, 0),
              t * t * 0.02)

# ===== 后处理 =====
print("\n[后处理] 色彩校正...")
canvas = np.clip(canvas, 0, 255).astype(np.uint8)

# 暖色调LAB调整
lab = cv2.cvtColor(canvas, cv2.COLOR_RGB2LAB).astype(np.float32)
l, a_ch, b_ch = cv2.split(lab)
a_ch *= 0.85
b_ch *= 1.25
lab = cv2.merge([l, np.clip(a_ch, 0, 255), np.clip(b_ch, 0, 255)])
result = cv2.cvtColor(lab.astype(np.uint8), cv2.COLOR_LAB2RGB)

# 微锐化
blur = cv2.GaussianBlur(result, (0, 0), 0.5)
result = cv2.addWeighted(result, 1.1, blur, -0.1, 0)

cv2.imwrite(os.path.join(OUT_DIR, "flash_hero_splat_v2.png"),
            cv2.cvtColor(result, cv2.COLOR_RGB2BGR))

t1 = time.time()
size = os.path.getsize(os.path.join(OUT_DIR, "flash_hero_splat_v2.png"))

# ===== 自检 =====
v_bgr = cv2.cvtColor(result, cv2.COLOR_RGB2BGR)
v_gray = cv2.cvtColor(v_bgr, cv2.COLOR_BGR2GRAY)
v_rgb = result
v_hsv = cv2.cvtColor(v_bgr, cv2.COLOR_BGR2HSV)

corr = np.corrcoef(v_rgb[:,:,0].ravel(), v_rgb[:,:,1].ravel())[0,1]

dft = np.fft.fft2(v_gray.astype(np.float32))
dft_shift = np.fft.fftshift(dft)
mask_low = np.zeros((H, W), dtype=np.uint8)
cv2.circle(mask_low, (W//2, H//2), 30, 1, -1)
low_pct = np.sum(np.abs(dft_shift) * mask_low) / max(np.sum(np.abs(dft_shift)), 1)

lap = cv2.Laplacian(v_gray, cv2.CV_64F).var()
sat = v_hsv[:,:,1].mean()
val = v_hsv[:,:,2].mean()
edges = cv2.Canny(v_gray, 30, 100)
edge_pct = cv2.countNonZero(edges) / (H*W) * 100

print(f"\n耗时: {t1-t0:.1f}s | 文件: {size:,} bytes")
print()
print("指标对比:           参考   v3    现在")
print(f"  R-G相关系数:      0.83  1.00  {corr:.3f}")
print(f"  低频占比:         19.4% 12.5% {low_pct:.1f}%")
print(f"  饱和度:           143   198   {sat:.0f}")
print(f"  亮度:             65    74    {val:.0f}")
print(f"  清晰度:           161   611   {lap:.0f}")
print(f"  边缘密度:         4.2%  4.3%  {edge_pct:.1f}%")
