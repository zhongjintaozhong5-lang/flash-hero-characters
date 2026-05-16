"""
闪光奇侠 · 高级笔触绘画引擎 v2
使用数字绘画技术：叠加笔触、纹理、色彩混合
"""
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageEnhance
import os, math, random

OUT_DIR = r"D:\flash-hero-characters"
W, H = 948, 1440  # 2x分辨率用于高质量输出
random.seed(42)

print("=" * 60)
print("  闪光奇侠 · 笔触绘画引擎 v2")
print("=" * 60)

def soft_circle(draw, cx, cy, r, color, alpha=255):
    """软边圆 - 模拟喷枪, color=(r,g,b)"""
    for i in range(r, 0, -1):
        a = int(alpha * (1 - i/r))
        if a <= 0: continue
        draw.ellipse([cx-i, cy-i, cx+i, cy+i],
                     fill=(color[0], color[1], color[2], a))

def brush_stroke(draw, x1, y1, x2, y2, color, width, pressure=1.0):
    """单根笔触, color=(r,g,b)"""
    steps = max(int(math.dist((x1,y1), (x2,y2)) * 0.5), 3)
    for i in range(steps):
        t = i / steps
        x = x1 + (x2-x1)*t + random.uniform(-0.5, 0.5)
        y = y1 + (y2-y1)*t + random.uniform(-0.5, 0.5)
        w = width * pressure * (0.8 + 0.2 * math.sin(t * math.pi))
        r = int(w/2)
        alpha = int(200 * pressure * (0.9 + 0.1 * math.sin(t * math.pi)))
        draw.ellipse([x-r, y-r, x+r, y+r],
                     fill=(color[0], color[1], color[2], alpha))

def paint_fill(draw, shape, color, texture_strength=0.1):
    """用纹理填充区域, color=(r,g,b)"""
    draw.polygon(shape, fill=(color[0], color[1], color[2], 255))
    min_x = min(p[0] for p in shape)
    max_x = max(p[0] for p in shape)
    min_y = min(p[1] for p in shape)
    max_y = max(p[1] for p in shape)
    for _ in range(int((max_x-min_x)*(max_y-min_y)*texture_strength*0.005)):
        x = random.randint(min_x, max_x)
        y = random.randint(min_y, max_y)
        noise = random.randint(-15, 15)
        c = (
            max(0, min(255, color[0] + noise)),
            max(0, min(255, color[1] + noise)),
            max(0, min(255, color[2] + noise)),
            random.randint(10, 40)
        )
        draw.point((x, y), fill=c)

canvas = Image.new('RGBA', (W, H), (5, 5, 15, 255))
draw = ImageDraw.Draw(canvas)

# =============================================
# 比例设定
# =============================================
cx, cy_base = W//2, 200
head_c = (cx, cy_base + 100)

scale = H / 720  # 相对于参考图的比例缩放

# =============================================
# STEP 1: 背景
# =============================================
print("[1/5] 绘制背景...")

for y in range(H):
    t = y / H
    r = int(5 + t * 12)
    g = int(5 + t * 8)
    b = int(18 + t * 25)
    draw.line([(0, y), (W, y)], fill=(r, g, b, 255))

# 月光
moon_cx, moon_cy = int(W*0.7), 150
for r in range(300, 0, -5):
    a = max(0, int(20 * (1 - r/300)))
    draw.ellipse([moon_cx-r, moon_cy-r, moon_cx+r, moon_cy+r],
                 fill=(255, 200, 120, a))

print("  -> 背景完成")

# =============================================
# STEP 2: 披风
# =============================================
print("[2/5] 绘制披风...")

cape_layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
cape_draw = ImageDraw.Draw(cape_layer)

cape_pts = [
    (cx-150, 280), (cx+150, 280), (cx+180, 340),
    (cx+220, 500), (cx+260, 750), (cx+240, 1000),
    (cx+180, 1250), (cx+100, 1380), (cx, 1420),
    (cx-100, 1380), (cx-180, 1250), (cx-240, 1000),
    (cx-260, 750), (cx-220, 500), (cx-180, 340),
]

# 多层披风渲染
for layer in range(5):
    alpha = 60 + layer * 40
    offset = layer * 3
    pts = [(p[0] + random.randint(-5, 5), p[1] + offset * 2) for p in cape_pts]
    cape_draw.polygon(pts, fill=(8 + layer*3, 5 + layer*2, 20 + layer*8, alpha))

# 披风褶皱线
for i in range(12):
    t = 0.15 + i * 0.065
    y1 = int(300 + t * 1150)
    w = int(150 * (1 - t*0.6))
    x_base = cx + int(math.sin(t * 4) * w * (1-t*0.3))
    pts = []
    for j in range(5):
        jt = j / 4
        x = x_base - w + jt * 2 * w + random.randint(-5, 5)
        y = y1 + jt * 40 + random.randint(-3, 3)
        pts.append((x, y))
    for j in range(len(pts)-1):
        brush_stroke(cape_draw, pts[j][0], pts[j][1],
                    pts[j+1][0], pts[j+1][1],
                    (0, 0, 10, 60), 3 + random.random()*2, 0.5)

# 披风高光
for i in range(15):
    t = random.uniform(0.2, 0.8)
    y_base = int(400 + t * 900)
    x_base = cx + int(math.sin(t * 3) * 100)
    soft_circle(cape_draw, x_base, y_base,
                random.randint(30, 80),
                (40, 30, 80, 15))

canvas = Image.alpha_composite(canvas, cape_layer)
print("  -> 披风完成")

# =============================================
# STEP 3: 身体 + 战衣
# =============================================
print("[3/5] 绘制战衣...")

body_layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
body_draw = ImageDraw.Draw(body_layer)

# 身体参数
sh_y = 300       # 肩高
ch_y = 400       # 胸
tb_y = 700       # 腰底
kn_y = 950       # 膝
ft_y = 1200      # 脚
sh_w = 140       # 肩宽
wa_w = 80        # 腰宽

# 躯干 - 倒三角
torso = [
    (cx - sh_w, sh_y), (cx + sh_w, sh_y),
    (cx + wa_w, tb_y), (cx - wa_w, tb_y)
]
body_draw.polygon(torso, fill=(15, 14, 45, 255))

# 胸肌阴影
body_draw.polygon([
    (cx - 60, sh_y + 50), (cx - 10, sh_y + 60),
    (cx - 10, sh_y + 110), (cx - 50, sh_y + 100)
], fill=(8, 6, 30, 180))

body_draw.polygon([
    (cx + 10, sh_y + 60), (cx + 60, sh_y + 50),
    (cx + 50, sh_y + 100), (cx + 10, sh_y + 110)
], fill=(8, 6, 30, 120))

# 腹肌阴影
body_draw.polygon([
    (cx - 40, sh_y + 150), (cx + 40, sh_y + 150),
    (cx + 30, sh_y + 210), (cx - 30, sh_y + 210)
], fill=(10, 8, 35, 150))

# 右臂 - 斜向上指天 (蓄力闪电)
arm_r = [
    (cx + sh_w - 10, sh_y + 20),
    (cx + sh_w + 40, sh_y + 60),
    (cx + sh_w + 30, sh_y - 80),
    (cx + sh_w - 20, sh_y - 200),
    (cx + sh_w - 40, sh_y - 280),
    (cx + sh_w - 35, sh_y - 280),
    (cx + sh_w - 20, sh_y - 200),
    (cx + sh_w + 10, sh_y - 80),
    (cx + sh_w - 5, sh_y + 10),
]
body_draw.polygon(arm_r, fill=(18, 16, 50, 255))

# 右臂高光
soft_circle(body_draw, cx + sh_w + 20, sh_y - 100, 35, (40, 30, 75, 30))

# 左臂 - 叉腰
arm_l = [
    (cx - sh_w + 10, sh_y + 20),
    (cx - sh_w - 20, sh_y + 60),
    (cx - sh_w - 40, sh_y + 120),
    (cx - sh_w - 30, sh_y + 180),
    (cx - wa_w + 10, tb_y - 30),
    (cx - wa_w + 20, tb_y - 40),
    (cx - sh_w - 15, sh_y + 180),
    (cx - sh_w - 25, sh_y + 120),
    (cx - sh_w - 5, sh_y + 60),
    (cx - sh_w + 15, sh_y + 25),
]
body_draw.polygon(arm_l, fill=(12, 10, 38, 255))

# 腿
leg_l = [
    (cx - wa_w + 15, tb_y),
    (cx - wa_w - 5, tb_y + 80),
    (cx - wa_w - 15, kn_y + 30),
    (cx - wa_w - 5, ft_y),
    (cx - wa_w + 15, ft_y),
    (cx - wa_w + 20, kn_y + 30),
    (cx - wa_w + 10, tb_y + 80),
    (cx - wa_w + 25, tb_y),
]
body_draw.polygon(leg_l, fill=(12, 10, 38, 255))

leg_r = [
    (cx + wa_w - 15, tb_y),
    (cx + wa_w + 5, tb_y + 80),
    (cx + wa_w + 15, kn_y + 30),
    (cx + wa_w + 5, ft_y),
    (cx + wa_w - 15, ft_y),
    (cx + wa_w - 20, kn_y + 30),
    (cx + wa_w - 10, tb_y + 80),
    (cx + wa_w - 25, tb_y),
]
body_draw.polygon(leg_r, fill=(10, 8, 35, 255))

# 头盔/头
head_y = 140
head_size = 50

# 蝙蝠风格尖耳头罩
head_pts = [
    (cx - head_size, head_y + head_size),       # 左下巴
    (cx - head_size - 5, head_y + 20),           # 左脸颊
    (cx - head_size - 15, head_y - 10),          # 左耳尖
    (cx - head_size + 10, head_y - 15),          # 左额
    (cx, head_y - 25),                           # 头顶
    (cx + head_size - 10, head_y - 15),          # 右额
    (cx + head_size + 15, head_y - 10),          # 右耳尖
    (cx + head_size + 5, head_y + 20),           # 右脸颊
    (cx + head_size, head_y + head_size),        # 右下巴
]
body_draw.polygon(head_pts, fill=(12, 10, 38, 255))

# 头高光
soft_circle(body_draw, cx + 15, head_y + 5, 30, (30, 25, 60, 25))

# 眼睛
eye_color = (200, 220, 255, 220)
body_draw.polygon([
    (cx - 25, head_y + 25), (cx - 15, head_y + 20),
    (cx - 12, head_y + 28), (cx - 20, head_y + 30),
], fill=eye_color)
body_draw.polygon([
    (cx + 25, head_y + 25), (cx + 15, head_y + 20),
    (cx + 12, head_y + 28), (cx + 20, head_y + 30),
], fill=eye_color)

# 眼睛发光
soft_circle(body_draw, cx - 18, head_y + 25, 10, (180, 200, 255, 15))
soft_circle(body_draw, cx + 18, head_y + 25, 10, (180, 200, 255, 15))

canvas = Image.alpha_composite(canvas, body_layer)
print("  -> 战衣完成")

# =============================================
# STEP 4: 金色装甲细节 + 星徽
# =============================================
print("[4/5] 绘制金色装甲和星徽...")

detail_layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
det_draw = ImageDraw.Draw(detail_layer)

gold = (220, 180, 30)
gold_dark = (170, 130, 15)
gold_light = (255, 220, 60)
rim_color = (255, 200, 50)
energy_color = (255, 200, 50)

# 肩甲 - 右
for i in range(3):
    off = i * 5
    det_draw.line([
        (cx + sh_w - 20 - off, sh_y + 5),
        (cx + sh_w + 20 + off, sh_y - 5 + off),
        (cx + sh_w + 15 + off, sh_y + 40 + off),
        (cx + sh_w - 15 - off, sh_y + 50 - off),
    ], fill=(gold[0]-i*15, gold[1]-i*10, gold[2]-i*5, 255), width=4-i)

# 肩甲 - 左
for i in range(3):
    off = i * 5
    det_draw.line([
        (cx - sh_w + 20 + off, sh_y + 5),
        (cx - sh_w - 20 - off, sh_y - 5 + off),
        (cx - sh_w - 15 - off, sh_y + 40 + off),
        (cx - sh_w + 15 + off, sh_y + 50 - off),
    ], fill=(gold[0]-i*15, gold[1]-i*10, gold[2]-i*5, 255), width=4-i)

# 胸甲金V
det_draw.line([(cx - 30, sh_y + 80), (cx, sh_y + 150)], fill=gold, width=3)
det_draw.line([(cx + 30, sh_y + 80), (cx, sh_y + 150)], fill=gold, width=3)

# 腰带
det_draw.rectangle([cx-wa_w-10, tb_y-12, cx+wa_w+10, tb_y+5],
                   fill=None, outline=gold, width=4)
det_draw.rectangle([cx-wa_w-10, tb_y-12, cx+wa_w+10, tb_y+5],
                   fill=(gold_dark[0], gold_dark[1], gold_dark[2], 80))

# 腰带扣
det_draw.rectangle([cx-15, tb_y-18, cx+15, tb_y+5],
                   fill=gold_dark, outline=gold_light, width=2)

# 腕环 - 右
det_draw.line([(cx + sh_w + 5, sh_y - 210), (cx + sh_w + 20, sh_y - 205)],
              fill=gold, width=5)
# 腕环 - 左
det_draw.line([(cx - sh_w - 25, sh_y + 130), (cx - sh_w - 10, sh_y + 135)],
              fill=gold, width=5)

# 靴子金边
det_draw.line([(cx - wa_w - 5, ft_y + 5), (cx - wa_w + 15, ft_y + 5)],
              fill=gold, width=4)
det_draw.line([(cx + wa_w - 15, ft_y + 5), (cx + wa_w + 5, ft_y + 5)],
              fill=gold, width=4)

# ===== 闪电星徽 =====
ex, ey = cx, sh_y + 120

# 外发光
for r in range(45, 0, -2):
    a = int(20 * (1 - r/45))
    draw.ellipse([ex-r, ey-r, ex+r, ey+r], fill=(255, 200, 50, a))

# 金色底座
det_draw.ellipse([ex-28, ey-28, ex+28, ey+28], fill=(180, 135, 15, 255))
det_draw.ellipse([ex-25, ey-25, ex+25, ey+25], fill=(200, 155, 25, 255))

# 星星
star_pts = []
for i in range(10):
    angle = -90 + i * 36
    r = 22 if i % 2 == 0 else 9
    px = ex + r * math.cos(math.radians(angle))
    py = ey + r * math.sin(math.radians(angle))
    star_pts.append((px, py))
det_draw.polygon(star_pts, fill=(255, 215, 0, 255))

# 星内闪电
flash_pts = [
    (ex-4, ey-12), (ex+6, ey-5), (ex+2, ey+4),
    (ex+12, ey+8), (ex-2, ey+16), (ex+4, ey+8),
    (ex-6, ey+3)
]
det_draw.polygon(flash_pts, fill=(255, 240, 80, 255))

# 星徽高光
det_draw.ellipse([ex-6, ey-18, ex-1, ey-10], fill=(255, 250, 200, 200))

canvas = Image.alpha_composite(canvas, detail_layer)
print("  -> 金色装甲和星徽完成")

# =============================================
# STEP 5: 光影特效 + 闪电 + 氛围
# =============================================
print("[5/5] 绘制光影特效...")

fx_layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
fx_draw = ImageDraw.Draw(fx_layer)

# 金色轮廓光 (右上方向光源)
rim_angle = math.radians(315)  # 从右上照来
rim_color = (255, 200, 50, 40)

# 右臂轮廓光
brush_stroke(fx_draw, cx+sh_w-15, sh_y-220, cx+sh_w+30, sh_y-80,
             rim_color, 6, 0.7)
brush_stroke(fx_draw, cx+sh_w-15, sh_y-260, cx+sh_w+5, sh_y-220,
             rim_color, 5, 0.6)

# 头轮廓光
head_rim_x = cx + head_size - 5
for y_off in range(-10, 40, 5):
    alpha = max(0, 35 - abs(y_off))
    pt = (head_rim_x + 5, head_y + 20 + y_off)
    fx_draw.ellipse([pt[0]-2, pt[1]-2, pt[0]+2, pt[1]+2],
                    fill=(255, 200, 50, alpha))

# 肩轮廓光
brush_stroke(fx_draw, cx+sh_w-5, sh_y-5, cx+sh_w+30, sh_y+20,
             rim_color, 5, 0.6)

# ===== 闪电 (从右手发出) =====
random.seed(12345)

def draw_bolt(d, x1, y1, x2, y2, color, width, segments=10, jitter=12):
    """画曲折闪电"""
    pts = [(x1, y1)]
    for i in range(1, segments):
        t = i / segments
        px = x1 + (x2-x1)*t + random.randint(-jitter, jitter)
        py = y1 + (y2-y1)*t + random.randint(-jitter, jitter)
        pts.append((px, py))
    pts.append((x2, y2))
    for i in range(len(pts)-1):
        # 外层发光
        d.line([pts[i], pts[i+1]], fill=(255, 200, 50, 40), width=width+8)
        d.line([pts[i], pts[i+1]], fill=(255, 220, 80, 80), width=width+4)
        # 核心
        d.line([pts[i], pts[i+1]], fill=color, width=width)

bolt_start = (cx + sh_w - 25, sh_y - 270)

# 主闪电 - 指向天空
draw_bolt(fx_draw, bolt_start[0], bolt_start[1],
          bolt_start[0]+50, bolt_start[1]-130,
          (255, 230, 80, 220), 4, 12, 18)

# 分支闪电
draw_bolt(fx_draw, bolt_start[0], bolt_start[1],
          bolt_start[0]+120, bolt_start[1]-60,
          (255, 210, 50, 150), 2, 8, 14)

draw_bolt(fx_draw, bolt_start[0], bolt_start[1],
          bolt_start[0]-30, bolt_start[1]-180,
          (255, 210, 50, 100), 2, 8, 16)

# 背景远处闪电
draw_bolt(fx_draw, 80, 200, 130, 80,
          (200, 180, 100, 40), 1, 6, 8)

draw_bolt(fx_draw, W-120, 250, W-80, 120,
          (200, 180, 100, 30), 1, 6, 8)

# ===== 身上金色能量纹路 =====
energy_color = (255, 200, 50, 20)
lines = [
    (cx-55, sh_y+50, cx-40, sh_y+100),
    (cx+55, sh_y+50, cx+40, sh_y+100),
    (cx-30, tb_y-40, cx-15, tb_y-20),
    (cx+30, tb_y-40, cx+15, tb_y-20),
    (cx-50, sh_y+130, cx-25, sh_y+170),
    (cx+50, sh_y+130, cx+25, sh_y+170),
]
for x1, y1, x2, y2 in lines:
    brush_stroke(fx_draw, x1, y1, x2, y2, energy_color, 3, 0.4)

# ===== 暗角 =====
for r in range(W, 0, -20):
    a = max(0, int(60 * (1 - r/W)))
    fx_draw.ellipse([cx-r, H//2-r, cx+r, H//2+r],
                    fill=(0, 0, 0, a))

canvas = Image.alpha_composite(canvas, fx_layer)

# ===== 最终色调微调 =====
print("  色调调整...")
# 转OpenCV做色彩微调
cv_img = cv2.cvtColor(np.array(canvas), cv2.COLOR_RGBA2BGR)

# 增加蓝色调
lab = cv2.cvtColor(cv_img, cv2.COLOR_BGR2LAB).astype(np.float32)
lab[:, :, 1] = lab[:, :, 1] * 0.9   # 减少绿色-红色
lab[:, :, 2] = lab[:, :, 2] * 1.1   # 增加蓝色-黄色
lab = np.clip(lab, 0, 255).astype(np.uint8)
cv_img = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)

# 适度锐化
blur = cv2.GaussianBlur(cv_img, (0, 0), 1.0)
cv_img = cv2.addWeighted(cv_img, 1.3, blur, -0.3, 0)

# 调整亮度和对比度
cv_img = cv2.convertScaleAbs(cv_img, alpha=1.05, beta=5)

# ===== 缩小到最终尺寸 =====
final = cv2.resize(cv_img, (W//2, H//2), interpolation=cv2.INTER_LANCZOS4)

cv2.imwrite(os.path.join(OUT_DIR, "flash_hero_painted_v2.png"), final)
print(f"  -> flash_hero_painted_v2.png ({W//2}x{H//2})")

# ===== 完成 =====
size = os.path.getsize(os.path.join(OUT_DIR, "flash_hero_painted_v2.png"))
print("\n" + "=" * 60)
print(f"  闪光奇侠 · 笔触绘画完成! ({size:,} bytes)")
print("=" * 60)
