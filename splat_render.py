"""
闪光奇侠 · 硬核高斯泼溅渲染引擎
每个笔触是2D高斯函数，叠加产生自然的软过渡
"""
import cv2
import numpy as np
from PIL import Image
import os, math, random, time

OUT_DIR = r"D:\flash-hero-characters"
W, H = 474, 720
random.seed(42)

print("=" * 60)
print("  闪光奇侠 · 高斯泼溅渲染引擎")
print("=" * 60)
t0 = time.time()

# =============================================
# 构建高斯泼溅笔触
# =============================================
def gaussian_2d(h, w, cy, cx, sigma_x, sigma_y, rotation=0):
    """生成2D高斯核"""
    y, x = np.mgrid[0:h, 0:w]
    if rotation != 0:
        theta = np.radians(rotation)
        x_rot = (x - cx) * np.cos(theta) + (y - cy) * np.sin(theta)
        y_rot = -(x - cx) * np.sin(theta) + (y - cy) * np.cos(theta)
    else:
        x_rot = x - cx
        y_rot = y - cy
    return np.exp(-0.5 * ((x_rot/sigma_x)**2 + (y_rot/sigma_y)**2))

def splat(canvas, cy, cx, sigma_x, sigma_y, color, intensity=1.0, rotation=0):
    """在画布上添加一个高斯笔触，color=(r,g,b)"""
    g = gaussian_2d(H, W, cy, cx, sigma_x, sigma_y, rotation)
    for c in range(3):
        canvas[:, :, c] += g * color[c] * intensity

def soft_shape(canvas, points, color, blur_radius=8, intensity=0.8):
    """用软边形状填充（多边形mask + 高斯模糊）"""
    mask = np.zeros((H, W), dtype=np.uint8)
    pts = np.array(points, dtype=np.int32).reshape(-1, 1, 2)
    cv2.fillPoly(mask, [pts], 255)
    soft_mask = cv2.GaussianBlur(mask.astype(np.float32), (0, 0), blur_radius) / 255.0
    for c in range(3):
        canvas[:, :, c] += soft_mask * color[c] * intensity

def gradient_fill(canvas, points, color_top, color_bot, blur=10):
    """渐变填充"""
    mask = np.zeros((H, W), dtype=np.uint8)
    pts = np.array(points, dtype=np.int32).reshape(-1, 1, 2)
    cv2.fillPoly(mask, [pts], 255)
    soft_mask = cv2.GaussianBlur(mask.astype(np.float32), (0, 0), blur) / 255.0
    y_vals = np.arange(H).reshape(-1, 1) / H
    for c in range(3):
        grad = color_top[c] + (color_bot[c] - color_top[c]) * y_vals
        canvas[:, :, c] += soft_mask * grad * 0.9

# 初始化画布 (float32, 0-255)
canvas = np.zeros((H, W, 3), dtype=np.float32)

# =============================================
# 参数
# =============================================
cx = W // 2  # 237
sh_y = 150   # 肩膀y
tb_y = 450   # 腰部y
ft_y = 650   # 脚y
sh_w = 120   # 肩半宽
wa_w = 65    # 腰半宽
hd_y = 80    # 头y
hd_s = 42    # 头大小

# 暖色调色板 (色相27附近 = 橙暖色系)
PALETTE = {
    'deep_navy':   (25, 20, 55),    # 深蓝紫 (战衣主色)
    'mid_navy':    (45, 38, 80),    # 中蓝
    'light_navy':  (70, 60, 110),   # 亮蓝
    'warm_dark':   (20, 15, 12),    # 暖深色 (披风)
    'warm_mid':    (60, 45, 30),    # 暖中色 (披风亮部)
    'gold':        (220, 175, 30),  # 金
    'gold_light':  (255, 215, 60),  # 亮金
    'skin':        (180, 150, 120), # 肤色
    'sky_dark':    (10, 8, 25),     # 夜空顶
    'sky_bot':     (18, 15, 35),    # 夜空底
    'moon':        (255, 210, 130), # 月光
    'eye_glow':    (200, 220, 255), # 眼
    'red':         (180, 50, 30),   # 红点缀
}

# =============================================
# 背景
# =============================================
print("[1/5] 背景 (高斯泼溅)...")
gradient_fill(canvas, [(0,0),(W,0),(W,H),(0,H)],
              PALETTE['sky_dark'], PALETTE['sky_bot'], blur=15)

# 月光 — 高斯泼溅
splat(canvas, 60, int(W*0.72), 180, 180, PALETTE['moon'], intensity=0.06)
splat(canvas, 80, int(W*0.74), 100, 100, PALETTE['moon'], intensity=0.04)

print("  背景完成")

# =============================================
# 披风 (高斯泼溅 + 软形状)
# =============================================
print("[2/5] 披风...")

# 披风大形
cape_points = [
    (cx-sh_w-20, sh_y), (cx+sh_w+20, sh_y),
    (cx+sh_w+50, 250), (cx+sh_w+70, 400),
    (cx+sh_w+60, 550), (cx+sh_w+30, 650),
    (cx, 700), (cx-sh_w-30, 650),
    (cx-sh_w-60, 550), (cx-sh_w-70, 400),
    (cx-sh_w-50, 250),
]
soft_shape(canvas, cape_points, PALETTE['warm_dark'], blur_radius=12, intensity=0.9)

# 披风亮部 — 暖色泼溅
for i in range(30):
    t = random.uniform(0.2, 0.85)
    y = int(200 + t * 450)
    sway = math.sin(t * 5) * 50
    x = cx + int(sway)
    sigma = random.uniform(15, 45)
    c = tuple(int(a + (b-a)*random.random()) for a, b in
              zip(PALETTE['warm_mid'], PALETTE['warm_dark']))
    splat(canvas, y, x, sigma, sigma*random.uniform(0.5, 1.5), c,
          intensity=random.uniform(0.05, 0.15), rotation=random.uniform(0, 360))

# 披风高光
for i in range(15):
    t = random.uniform(0.15, 0.6)
    y = int(180 + t * 350)
    x = cx + int(math.sin(t * 4) * (sh_w+30) * (1-t*0.5))
    splat(canvas, y, x, random.uniform(10, 30), random.uniform(10, 30),
          PALETTE['warm_mid'], intensity=0.06, rotation=random.uniform(0, 360))

print("  披风完成")

# =============================================
# 战衣 (软形状 + 高斯泼溅)
# =============================================
print("[3/5] 战衣...")

# 躯干
torso = [(cx-sh_w, sh_y), (cx+sh_w, sh_y),
         (cx+wa_w+5, tb_y), (cx-wa_w-5, tb_y)]
gradient_fill(canvas, torso, PALETTE['light_navy'], PALETTE['deep_navy'], blur=8)

# 躯干高光
splat(canvas, sh_y+60, cx-15, 40, 55, PALETTE['light_navy'], intensity=0.2)
splat(canvas, sh_y+100, cx-10, 50, 60, PALETTE['mid_navy'], intensity=0.15)

# 躯干阴影
splat(canvas, tb_y-40, cx, 55, 35, (5, 3, 15), intensity=0.2)

# 右臂指天
arm_r = [(cx+sh_w-8, sh_y+10), (cx+sh_w+25, sh_y+25),
         (cx+sh_w+30, sh_y-20), (cx+sh_w+10, sh_y-100),
         (cx+sh_w-10, sh_y-180), (cx+sh_w-25, sh_y-230),
         (cx+sh_w-30, sh_y-240), (cx+sh_w-20, sh_y-230),
         (cx+sh_w-5, sh_y-180), (cx+sh_w+15, sh_y-100),
         (cx+sh_w+25, sh_y-20), (cx+sh_w-3, sh_y+8)]
soft_shape(canvas, arm_r, PALETTE['mid_navy'], blur_radius=6, intensity=0.9)

# 右臂高光 (从右上打光)
splat(canvas, sh_y-50, cx+sh_w+10, 20, 40, PALETTE['light_navy'], intensity=0.2,
      rotation=30)
splat(canvas, sh_y-150, cx+sh_w-5, 18, 35, PALETTE['light_navy'], intensity=0.15,
      rotation=20)

# 左臂叉腰
arm_l = [(cx-sh_w+8, sh_y+10), (cx-sh_w-15, sh_y+35),
         (cx-sh_w-30, sh_y+80), (cx-sh_w-28, sh_y+130),
         (cx-sh_w-20, sh_y+170), (cx-wa_w+5, tb_y-15),
         (cx-wa_w+10, tb_y-18), (cx-sh_w-10, sh_y+170),
         (cx-sh_w-20, sh_y+130), (cx-sh_w-22, sh_y+80),
         (cx-sh_w-8, sh_y+35), (cx-sh_w+12, sh_y+12)]
soft_shape(canvas, arm_l, PALETTE['deep_navy'], blur_radius=6, intensity=0.85)

# 左臂阴影
splat(canvas, sh_y+80, cx-sh_w-20, 20, 35, (5, 3, 10), intensity=0.15, rotation=20)

# 腿
leg_l = [(cx-wa_w+8, tb_y), (cx-wa_w-5, tb_y+40),
         (cx-wa_w-12, 550), (cx-wa_w-5, ft_y),
         (cx-wa_w+8, ft_y), (cx-wa_w+10, 550),
         (cx-wa_w+5, tb_y+40)]
soft_shape(canvas, leg_l, PALETTE['deep_navy'], blur_radius=5, intensity=0.85)
splat(canvas, 520, cx-wa_w-10, 15, 30, PALETTE['light_navy'], intensity=0.08, rotation=5)

leg_r = [(cx+wa_w-8, tb_y), (cx+wa_w+5, tb_y+40),
         (cx+wa_w+12, 550), (cx+wa_w+5, ft_y),
         (cx+wa_w-8, ft_y), (cx+wa_w-10, 550),
         (cx+wa_w-5, tb_y+40)]
soft_shape(canvas, leg_r, PALETTE['deep_navy'], blur_radius=5, intensity=0.85)
splat(canvas, 520, cx+wa_w+10, 15, 30, PALETTE['light_navy'], intensity=0.06, rotation=5)

# 头罩
head = [(cx-hd_s, hd_y+hd_s), (cx-hd_s-5, hd_y+15),
        (cx-hd_s-15, hd_y-5), (cx-hd_s+8, hd_y-12),
        (cx, hd_y-18), (cx+hd_s-8, hd_y-12),
        (cx+hd_s+15, hd_y-5), (cx+hd_s+5, hd_y+15),
        (cx+hd_s, hd_y+hd_s)]
soft_shape(canvas, head, PALETTE['deep_navy'], blur_radius=4, intensity=0.9)

# 头罩高光
splat(canvas, hd_y-5, cx+5, 15, 20, PALETTE['light_navy'], intensity=0.12)

# 眼睛
for side in [-1, 1]:
    ex = cx + side * 18
    ey = hd_y + 22
    soft_shape(canvas, [(ex-4, ey-2), (ex+4, ey-3), (ex+5, ey+2), (ex-3, ey+3)],
               PALETTE['eye_glow'], blur_radius=2, intensity=0.9)
    splat(canvas, ey, ex, 5, 4, PALETTE['eye_glow'], intensity=0.08)

# 颈部阴影
soft_shape(canvas, [(cx-15, hd_y+hd_s), (cx+15, hd_y+hd_s),
                     (cx+10, sh_y), (cx-10, sh_y)],
           (3, 2, 10), blur_radius=5, intensity=0.3)

print("  战衣完成")

# =============================================
# 金色装甲
# =============================================
print("[4/5] 金色装甲...")

# 肩甲 — 用高斯泼溅
for side in [-1, 1]:
    off = side * sh_w
    for i in range(6):
        t = i / 5
        x = cx + off + side * (-15 + t * 35)
        y = sh_y - 5 + t * 40
        sigma_x = 6 + t * 8
        sigma_y = 3 + t * 6
        # 金色渐变
        gold_c = (int(200 + t*20), int(160 + t*15), int(20 + t*40))
        splat(canvas, int(y), int(x), sigma_x, sigma_y, gold_c,
              intensity=0.5, rotation=30-off//10)

# 胸甲V
for i in range(15):
    t = i / 14
    x = cx - 30 + t * 30
    y = sh_y + 80 + t * 65
    splat(canvas, int(y), int(x), 3, 6, PALETTE['gold'], intensity=0.6, rotation=50)
    x2 = cx + 30 - t * 30
    splat(canvas, int(y), int(x2), 3, 6, PALETTE['gold'], intensity=0.6, rotation=-50)

# 腰带 (高斯泼溅线条)
for x in range(cx-wa_w-5, cx+wa_w+5, 2):
    splat(canvas, tb_y-8, x, 2, 3, PALETTE['gold'], intensity=0.6)
    splat(canvas, tb_y-3, x, 2, 3, PALETTE['gold_light'], intensity=0.3)

# 腰带扣
splat(canvas, tb_y-12, cx, 18, 14, (180, 140, 15), intensity=0.7)
splat(canvas, tb_y-12, cx, 12, 10, PALETTE['gold'], intensity=0.5)
splat(canvas, tb_y-8, cx, 4, 4, PALETTE['gold_light'], intensity=0.8)

# 腕环 - 右
for x in range(cx+sh_w, cx+sh_w+18):
    splat(canvas, sh_y-200, x, 2, 4, PALETTE['gold'], intensity=0.5)

# 腕环 - 左
for x in range(cx-sh_w-15, cx-sh_w-3):
    splat(canvas, sh_y+120, x, 2, 4, PALETTE['gold'], intensity=0.5)

# 靴子金边
splat(canvas, ft_y+2, cx-wa_w+5, 18, 3, PALETTE['gold'], intensity=0.5)
splat(canvas, ft_y+2, cx+wa_w-5, 18, 3, PALETTE['gold'], intensity=0.5)

print("  金色装甲完成")

# =============================================
# 闪电星徽
# =============================================
print("[5/5] 闪电星徽与光影特效...")

ex, ey = cx, sh_y + 80

# 强力外发光
for r in range(50, 0, -2):
    splat(canvas, ey, ex, r, r, (255, 200, 50), intensity=0.005 * (1 - r/50))

# 金色底座
splat(canvas, ey, ex, 22, 22, (200, 155, 20), intensity=0.8)
splat(canvas, ey, ex, 18, 18, (215, 170, 25), intensity=0.6)

# 五角星 (高斯点串)
for i in range(5):
    angle = math.radians(-90 + i * 72)
    for t in np.linspace(0, 1, 8):
        r = 20 * (1 - t * 0.6)
        px = ex + r * math.cos(angle)
        py = ey + r * math.sin(angle)
        splat(canvas, int(py), int(px), 3, 3, PALETTE['gold_light'], intensity=0.6)
    # 内角
    angle2 = math.radians(-90 + i * 72 + 36)
    for t in np.linspace(0, 1, 5):
        r = 8 * (1 - t * 0.5)
        px = ex + r * math.cos(angle2)
        py = ey + r * math.sin(angle2)
        splat(canvas, int(py), int(px), 2, 2, PALETTE['gold_light'], intensity=0.5)

# 闪电
fl_pts = [(ex-3, ey-8), (ex+5, ey-3), (ex+2, ey+3), (ex+10, ey+6),
          (ex-1, ey+12), (ex+3, ey+6), (ex-4, ey+2)]
for px, py in fl_pts:
    splat(canvas, int(py), int(px), 4, 4, (255, 240, 80), intensity=0.7)

# ===== 光影特效 =====
# 金色轮廓光 (右上)
rim_sigma = 6
for y_off in range(-200, -50, 5):
    y = sh_y + y_off
    x = cx + sh_w + int(y_off * 0.3)
    splat(canvas, y, x, rim_sigma, rim_sigma*2, (255, 200, 50),
          intensity=0.04, rotation=30)

# 头轮廓光
for y_off in range(0, 40, 3):
    y = hd_y + y_off
    x = cx + hd_s + 3
    splat(canvas, y, x, 3, 6, (255, 200, 50), intensity=0.04, rotation=10)

# 肩轮廓光
for x_off in range(0, 30, 2):
    x = cx + sh_w + x_off
    y = sh_y + int(x_off * 0.5)
    splat(canvas, y, x, 3, 5, (255, 200, 50), intensity=0.04, rotation=-20)

# 闪电从右手发出
random.seed(12345)
def add_bolt(canvas, x1, y1, x2, y2, color, width, seg=10, jit=12):
    pts = [(x1, y1)]
    for i in range(1, seg):
        t = i / seg
        pts.append((x1 + (x2-x1)*t + random.randint(-jit, jit),
                     y1 + (y2-y1)*t + random.randint(-jit, jit)))
    pts.append((x2, y2))
    for i in range(len(pts)-1):
        cx_, cy_ = (pts[i][0]+pts[i+1][0])//2, (pts[i][1]+pts[i+1][1])//2
        dist = math.dist(pts[i], pts[i+1])
        splat(canvas, cy_, cx_, width*3, dist//2, (255, 200, 50, 0.03),
              intensity=0.04, rotation=math.degrees(math.atan2(pts[i+1][1]-pts[i][1], pts[i+1][0]-pts[i][0])))
        splat(canvas, cy_, cx_, width, dist//2, color, intensity=0.5,
              rotation=math.degrees(math.atan2(pts[i+1][1]-pts[i][1], pts[i+1][0]-pts[i][0])))

bx, by = cx + sh_w - 15, sh_y - 225
add_bolt(canvas, bx, by, bx+50, by-130, (255, 230, 80), 3, 12, 18)
add_bolt(canvas, bx, by, bx+120, by-60, (255, 210, 50), 2, 8, 14)
add_bolt(canvas, bx, by, bx-30, by-180, (255, 210, 50), 2, 8, 16)
add_bolt(canvas, 60, 180, 110, 70, (200, 180, 100), 1, 6, 8)
add_bolt(canvas, W-90, 220, W-60, 100, (200, 180, 100), 1, 6, 8)

# 暗角
for r in range(300, 0, -10):
    a = max(0, 40 * (1 - r/300))
    splat(canvas, H//2, cx, r, r, (0, 0, 0), intensity=a/255*0.5)

print("  特效完成")

# =============================================
# 后处理
# =============================================
print("\n[后处理] 色彩校正...")

# 钳位到0-255
canvas = np.clip(canvas, 0, 255).astype(np.uint8)

# 转换为暖色调 — LAB色彩空间调整
lab = cv2.cvtColor(canvas, cv2.COLOR_RGB2LAB).astype(np.float32)
l, a_ch, b_ch = cv2.split(lab)

# 暖化: 增加b通道(黄蓝轴中的黄色), 减少a通道(红绿轴中的红色)
a_ch *= 0.9
b_ch *= 1.3
# 限制范围
a_ch = np.clip(a_ch, 0, 255)
b_ch = np.clip(b_ch, 0, 255)

# CLAHE增强局部对比度
clahe = cv2.createCLAHE(clipLimit=1.5, tileGridSize=(6, 6))
l = clahe.apply(l.astype(np.uint8))

# 重新组合
lab = cv2.merge([l.astype(np.float32), a_ch, b_ch])
lab = np.clip(lab, 0, 255).astype(np.uint8)
result = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)

# 柔和锐化
blur = cv2.GaussianBlur(result, (0, 0), 0.6)
result = cv2.addWeighted(result, 1.2, blur, -0.2, 0)

# 轻微暗角
for r in range(W, 0, -15):
    a = max(0, 15 * (1 - r/(W*0.75)))
    cv2.circle(result, (cx, H//2), r, (0, 0, 0), 1)

# 保存
result_bgr = cv2.cvtColor(result, cv2.COLOR_RGB2BGR)
cv2.imwrite(os.path.join(OUT_DIR, "flash_hero_splat.png"), result_bgr)

t1 = time.time()
size = os.path.getsize(os.path.join(OUT_DIR, "flash_hero_splat.png"))

print("\n" + "=" * 60)
print(f"  高斯泼溅渲染完成! ({t1-t0:.1f}s)")
print(f"  文件: flash_hero_splat.png ({size:,} bytes)")
print("=" * 60)

# ===== 自检 =====
check = cv2.cvtColor(result_bgr, cv2.COLOR_BGR2GRAY)
check_edges = cv2.Canny(check, 30, 100)
check_edge_pct = cv2.countNonZero(check_edges) / check.size * 100
check_lap = cv2.Laplacian(check, cv2.CV_64F).var()
check_hsv = cv2.cvtColor(result_bgr, cv2.COLOR_BGR2HSV)
check_v = check_hsv[:,:,2].mean()
check_s = check_hsv[:,:,1].mean()
check_hue = check_hsv[:,:,0].mean()

print(f"\n自检对比: 参考 | 之前v3 | 现在")
print(f"  清晰度: 161 | 611 | {check_lap:.0f}")
print(f"  饱和度: 143 | 198 | {check_s:.0f}")
print(f"  色相:   27  | 83  | {check_hue:.0f}")
print(f"  亮度:   65  | 74  | {check_v:.0f}")
print(f"  边缘:   4.2%| 4.3%| {check_edge_pct:.1f}%")
