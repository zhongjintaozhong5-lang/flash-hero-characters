"""
闪光奇侠 · v3 基于图像分析反馈
修复: 角色太小 / 细节不足 / 太暗 / 缺少立体感
"""
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageEnhance
import os, math, random

OUT_DIR = r"D:\flash-hero-characters"
W, H = 948, 1440  # 2x
random.seed(42)

print("=" * 60)
print("  闪光奇侠 · v3 数据驱动重绘")
print("=" * 60)

# 辅助函数
def soft_spot(draw, cx, cy, r, color, alpha=255):
    for i in range(r, 0, -1):
        a = int(alpha * (1 - i/r))
        if a <= 0: continue
        draw.ellipse([cx-i, cy-i, cx+i, cy+i],
                     fill=(color[0], color[1], color[2], a))

def brush(draw, x1, y1, x2, y2, color, width, pressure=1.0):
    steps = max(int(math.dist((x1,y1), (x2,y2)) * 0.6), 3)
    for i in range(steps):
        t = i / steps
        x = x1 + (x2-x1)*t + random.uniform(-0.3, 0.3)
        y = y1 + (y2-y1)*t + random.uniform(-0.3, 0.3)
        w = width * pressure * (0.7 + 0.3 * math.sin(t * math.pi))
        r = max(1, int(w/2))
        a = int(200 * pressure * (0.8 + 0.2 * math.sin(t * math.pi)))
        draw.ellipse([x-r, y-r, x+r, y+r],
                     fill=(color[0], color[1], color[2], a))

canvas = Image.new('RGBA', (W, H), (8, 8, 22, 255))
draw = ImageDraw.Draw(canvas)

# =============================================
# 比例设定 (角色放大！)
# =============================================
cx = W // 2
# 角色参数 — 大幅放大
scale = 1.5  # 比之前大 1.5x
sh_y = 220       # 肩上移
tb_y = 680       # 腰
kn_y = 920       # 膝
ft_y = 1250      # 脚
sh_w = 170       # 肩宽放大
wa_w = 95        # 腰宽
hd_y = 130       # 头
hd_s = 60        # 头大小

# =============================================
# 背景 - 夜空 + 月光
# =============================================
print("[1/6] 背景...")
for y in range(H):
    t = y / H
    r = int(5 + t * 15)
    g = int(5 + t * 10)
    b = int(20 + t * 30)
    draw.line([(0, y), (W, y)], fill=(r, g, b, 255))

# 月亮
for r in range(350, 0, -5):
    a = max(0, int(25 * (1 - r/350)))
    draw.ellipse([int(W*0.75)-r, 100-r, int(W*0.75)+r, 100+r],
                 fill=(255, 220, 150, a))

# 云层雾效
for _ in range(30):
    x = random.randint(0, W)
    y = random.randint(0, H//3)
    soft_spot(draw, x, y, random.randint(50, 200), (200, 180, 150), random.randint(2, 8))

print("  -> 背景完成")

# =============================================
# 披风 - 更大更飘
# =============================================
print("[2/6] 披风...")

cape = Image.new('RGBA', (W, H), (0, 0, 0, 0))
cd = ImageDraw.Draw(cape)

# 多层披风
cape_w = sh_w + 60
for layer in range(8):
    off = layer * 4
    a = 30 + layer * 30
    r = 8 + layer * 2
    g2 = 5 + layer * 2
    b2 = 20 + layer * 10
    pts = [
        (cx - cape_w - off, sh_y + 20),
        (cx + cape_w + off, sh_y + 20),
        (cx + cape_w + 60 + off, 500 + layer*5),
        (cx + cape_w + 80 + off, 800 + layer*5),
        (cx + cape_w + 40 + off, 1100 + layer*3),
        (cx + cape_w//2, 1350),
        (cx, 1420),
        (cx - cape_w//2, 1350),
        (cx - cape_w - 40 - off, 1100 + layer*3),
        (cx - cape_w - 80 - off, 800 + layer*5),
        (cx - cape_w - 60 - off, 500 + layer*5),
    ]
    cd.polygon(pts, fill=(r, g2, b2, a))

# 披风褶皱 — 增加细节线条 6x
for i in range(40):
    t = 0.1 + i * 0.023
    y = int(350 + t * 1050)
    sway = math.sin(t * 4.5) * 80
    x = cx + int(sway)
    brush(cd, x-10, y, x+5, y+random.randint(30, 80),
          (0, 0, 5), random.randint(2, 4), 0.3+random.random()*0.4)

# 高光
for _ in range(25):
    t = random.uniform(0.15, 0.7)
    y = int(350 + t * 900)
    x = cx + int(math.sin(t * 3) * 120)
    soft_spot(cd, x, y, random.randint(30, 100), (50, 40, 90), random.randint(5, 15))

canvas = Image.alpha_composite(canvas, cape)
print("  -> 披风完成")

# =============================================
# 战衣 (大比例角色)
# =============================================
print("[3/6] 战衣...")

body = Image.new('RGBA', (W, H), (0, 0, 0, 0))
bd = ImageDraw.Draw(body)

# 躯干
torso = [(cx - sh_w, sh_y), (cx + sh_w, sh_y),
         (cx + wa_w + 5, tb_y), (cx - wa_w - 5, tb_y)]
bd.polygon(torso, fill=(18, 16, 55, 255))

# 胸肌分层 — 更多细节
bd.polygon([(cx-70, sh_y+50), (cx-5, sh_y+60), (cx-5, sh_y+130), (cx-60, sh_y+120)],
           fill=(8, 6, 30, 180))
bd.polygon([(cx+5, sh_y+60), (cx+70, sh_y+50), (cx+60, sh_y+120), (cx+5, sh_y+130)],
           fill=(12, 10, 35, 120))

# 腹肌
for i, (y1, y2) in enumerate([(sh_y+140, sh_y+170), (sh_y+180, sh_y+210), (sh_y+220, sh_y+250)]):
    bw = int(50 - i * 8)
    bd.polygon([(cx-bw, y1), (cx+bw, y1), (cx+bw-10, y2), (cx-bw+10, y2)],
               fill=(10, 8, 35, 100-i*15))

# 右臂指天 (蓄电)
arm_r = [(cx + sh_w - 10, sh_y + 15),
         (cx + sh_w + 30, sh_y + 40),
         (cx + sh_w + 40, sh_y - 30),
         (cx + sh_w + 20, sh_y - 120),
         (cx + sh_w - 10, sh_y - 200),
         (cx + sh_w - 30, sh_y - 260),
         (cx + sh_w - 35, sh_y - 270),
         (cx + sh_w - 25, sh_y - 260),
         (cx + sh_w - 5, sh_y - 200),
         (cx + sh_w + 25, sh_y - 120),
         (cx + sh_w + 35, sh_y - 30),
         (cx + sh_w - 5, sh_y + 10)]
bd.polygon(arm_r, fill=(20, 18, 58, 255))

# 二头肌高光
soft_spot(bd, cx + sh_w + 15, sh_y - 80, 30, (50, 40, 85, 40))

# 左手叉腰
arm_l = [(cx - sh_w + 10, sh_y + 15),
         (cx - sh_w - 25, sh_y + 50),
         (cx - sh_w - 45, sh_y + 110),
         (cx - sh_w - 40, sh_y + 170),
         (cx - sh_w - 25, sh_y + 220),
         (cx - wa_w + 5, tb_y - 20),
         (cx - wa_w + 15, tb_y - 25),
         (cx - sh_w - 15, sh_y + 220),
         (cx - sh_w - 30, sh_y + 170),
         (cx - sh_w - 35, sh_y + 110),
         (cx - sh_w - 15, sh_y + 50),
         (cx - sh_w + 15, sh_y + 20)]
bd.polygon(arm_l, fill=(14, 12, 45, 255))

# 左臂阴影
bd.polygon([(cx-sh_w-20, sh_y+60), (cx-sh_w-10, sh_y+60), (cx-sh_w-15, sh_y+150)],
           fill=(5, 3, 20, 120))

# 腿
for side, col_l, col_r in [(-1, (14, 12, 45), (12, 10, 38)), (1, (12, 10, 38), (10, 8, 32))]:
    off = side * wa_w
    # 大腿
    thigh = [(cx + off - side*15, tb_y),
             (cx + off + side*15, tb_y),
             (cx + off + side*20, 900),
             (cx + off - side*20, 900)]
    bd.polygon(thigh, fill=col_l if side < 0 else col_r)
    # 小腿
    shin = [(cx + off - side*15, 900),
            (cx + off + side*15, 900),
            (cx + off + side*10, ft_y),
            (cx + off - side*10, ft_y)]
    bd.polygon(shin, fill=col_l if side < 0 else col_r)

# 腿外侧高光
for side in [-1, 1]:
    off = side * wa_w
    soft_spot(bd, cx + off - side*25, 950, 25, (30, 25, 65, 30))

# 头罩
head = [(cx - hd_s, hd_y + hd_s),
        (cx - hd_s - 8, hd_y + 20),
        (cx - hd_s - 22, hd_y - 10),  # 左尖耳
        (cx - hd_s + 10, hd_y - 18),
        (cx, hd_y - 28),              # 头顶
        (cx + hd_s - 10, hd_y - 18),
        (cx + hd_s + 22, hd_y - 10),  # 右尖耳
        (cx + hd_s + 8, hd_y + 20),
        (cx + hd_s, hd_y + hd_s)]
bd.polygon(head, fill=(14, 12, 45, 255))

# 头顶高光
soft_spot(bd, cx, hd_y - 10, 25, (35, 30, 70, 30))

# 眼睛
for side in [-1, 1]:
    ex = cx + side * 22
    ey2 = hd_y + 28
    eye_pts = [(ex-5, ey2-3), (ex+5, ey2-5), (ex+7, ey2+2), (ex-3, ey2+4)]
    bd.polygon(eye_pts, fill=(210, 230, 255, 230))
    soft_spot(bd, ex, ey2, 8, (180, 200, 255, 25))

# 颈/喉部阴影
bd.polygon([(cx-25, hd_y+hd_s), (cx+25, hd_y+hd_s), (cx+15, sh_y), (cx-15, sh_y)],
           fill=(5, 3, 15, 150))

canvas = Image.alpha_composite(canvas, body)
print("  -> 战衣完成")

# =============================================
# 金色装甲
# =============================================
print("[4/6] 金色装甲...")

detail = Image.new('RGBA', (W, H), (0, 0, 0, 0))
dd = ImageDraw.Draw(detail)

gold = (220, 180, 30)
godark = (170, 130, 15)
golite = (255, 220, 60)

# 肩甲 (多层)
for side in [-1, 1]:
    off = side * sh_w
    for i in range(4):
        loff = i * 3
        dd.line([(cx+off-side*15-loff, sh_y-5+loff),
                 (cx+off+side*25+loff, sh_y-10+loff*2),
                 (cx+off+side*20+loff*2, sh_y+35+loff*2)],
                fill=(gold[0]-i*12, gold[1]-i*8, gold[2]+i*5), width=5-i)

# 胸甲V
dd.line([(cx-35, sh_y+70), (cx, sh_y+145)], fill=gold, width=4)
dd.line([(cx+35, sh_y+70), (cx, sh_y+145)], fill=gold, width=4)

# 胸甲V高光
dd.line([(cx-32, sh_y+72), (cx-2, sh_y+142)], fill=golite, width=1)
dd.line([(cx+32, sh_y+72), (cx+2, sh_y+142)], fill=golite, width=1)

# 中心线装饰
dd.line([(cx, sh_y+145), (cx, sh_y+180)], fill=gold, width=2)

# 腰带
dd.rectangle([cx-wa_w-12, tb_y-14, cx+wa_w+12, tb_y+2],
             fill=(godark[0], godark[1], godark[2], 180), outline=gold, width=4)
# 腰带铆钉
for side in [-1, 1]:
    for x_off in [-30, -15, 15, 30]:
        bx = cx + side * x_off
        dd.ellipse([bx-3, tb_y-10, bx+3, tb_y-2], fill=golite)

# 腰带扣
dd.rectangle([cx-18, tb_y-22, cx+18, tb_y+2],
             fill=godark, outline=golite, width=2)
dd.ellipse([cx-4, tb_y-12, cx+4, tb_y-4], fill=golite)

# 腕环
dd.line([(cx+sh_w, sh_y-200), (cx+sh_w+20, sh_y-195)], fill=gold, width=6)
dd.line([(cx-sh_w-20, sh_y+120), (cx-sh_w-5, sh_y+125)], fill=gold, width=6)

# 靴金边
for off in [-1, 1]:
    dd.line([(cx+off*wa_w-off*12, ft_y+2), (cx+off*wa_w+off*18, ft_y+2)],
            fill=gold, width=5)
    dd.line([(cx+off*wa_w-off*10, ft_y+5), (cx+off*wa_w+off*16, ft_y+5)],
            fill=golite, width=2)

canvas = Image.alpha_composite(canvas, detail)
print("  -> 金色装甲完成")

# =============================================
# 闪电星徽 (加大发光)
# =============================================
print("[5/6] 闪电星徽...")

star = Image.new('RGBA', (W, H), (0, 0, 0, 0))
sd = ImageDraw.Draw(star)

ex, ey = cx, sh_y + 115

# 强烈外发光
for r in range(60, 0, -1):
    a = max(0, int(25 * (1 - r/60)))
    sd.ellipse([ex-r, ey-r, ex+r, ey+r], fill=(255, 200, 50, a))

# 外圈光晕
sd.ellipse([ex-35, ey-35, ex+35, ey+35], fill=(220, 170, 20, 80))
sd.ellipse([ex-30, ey-30, ex+30, ey+30], fill=(200, 155, 20, 200))
sd.ellipse([ex-25, ey-25, ex+25, ey+25], fill=(210, 165, 25, 255))

# 五角星
pts = []
for i in range(10):
    angle = -90 + i * 36
    r = 22 if i % 2 == 0 else 9
    pts.append((ex + r * math.cos(math.radians(angle)),
                ey + r * math.sin(math.radians(angle))))
sd.polygon(pts, fill=(255, 215, 0, 255))

# 第二层星 (小一点)
pts2 = []
for i in range(10):
    angle = -90 + i * 36
    r = 18 if i % 2 == 0 else 7
    pts2.append((ex + r * math.cos(math.radians(angle)),
                 ey + r * math.sin(math.radians(angle))))
sd.polygon(pts2, fill=(255, 235, 60, 255))

# 闪电
flash = [(ex-4, ey-10), (ex+6, ey-4), (ex+2, ey+4),
         (ex+12, ey+8), (ex-2, ey+16), (ex+4, ey+8), (ex-6, ey+3)]
sd.polygon(flash, fill=(255, 245, 90, 255))

# 星徽高光点
sd.ellipse([ex-5, ey-18, ex-1, ey-10], fill=(255, 255, 220, 200))

canvas = Image.alpha_composite(canvas, star)
print("  -> 闪电星徽完成")

# =============================================
# 光影特效 (多些层次)
# =============================================
print("[6/6] 光影特效...")

fx = Image.new('RGBA', (W, H), (0, 0, 0, 0))
fd = ImageDraw.Draw(fx)

# 金色轮廓光 — 右上光源
rim = (255, 200, 50)
# 右臂轮廓
brush(fd, cx+sh_w-10, sh_y-200, cx+sh_w+25, sh_y-60, rim, 8, 0.7)
brush(fd, cx+sh_w-10, sh_y-250, cx+sh_w+5, sh_y-200, rim, 6, 0.6)
# 头
brush(fd, cx+hd_s+5, hd_y+15, cx+hd_s+15, hd_y+40, rim, 5, 0.5)
# 肩
brush(fd, cx+sh_w-10, sh_y-5, cx+sh_w+30, sh_y+25, rim, 6, 0.6)

# 身上金色能量纹路
for x1, y1, x2, y2 in [
    (cx-55, sh_y+45, cx-40, sh_y+90),
    (cx+55, sh_y+45, cx+40, sh_y+90),
    (cx-40, sh_y+130, cx-20, sh_y+160),
    (cx+40, sh_y+130, cx+20, sh_y+160),
    (cx-25, tb_y-35, cx-10, tb_y-18),
    (cx+25, tb_y-35, cx+10, tb_y-18),
]:
    brush(fd, x1, y1, x2, y2, (255, 200, 50), 3, 0.3)

# 闪电 — 从右手发出
random.seed(12345)

def draw_bolt(d, x1, y1, x2, y2, color, width, seg=12, jit=18):
    pts = [(x1, y1)]
    for i in range(1, seg):
        t = i / seg
        pts.append((x1 + (x2-x1)*t + random.randint(-jit, jit),
                     y1 + (y2-y1)*t + random.randint(-jit, jit)))
    pts.append((x2, y2))
    for i in range(len(pts)-1):
        d.line([pts[i], pts[i+1]], fill=(255, 200, 50, 40), width=width+10)
        d.line([pts[i], pts[i+1]], fill=(255, 220, 80, 80), width=width+5)
        d.line([pts[i], pts[i+1]], fill=color, width=width)

bx, by = cx + sh_w - 20, sh_y - 255
draw_bolt(fd, bx, by, bx+60, by-150, (255, 235, 80, 220), 5, 14, 22)
draw_bolt(fd, bx, by, bx+140, by-70, (255, 215, 50, 150), 3, 10, 18)
draw_bolt(fd, bx, by, bx-40, by-200, (255, 215, 50, 100), 2, 10, 20)
draw_bolt(fd, 70, 200, 140, 70, (200, 180, 100, 35), 1, 7, 10)
draw_bolt(fd, W-110, 250, W-70, 110, (200, 180, 100, 25), 1, 7, 10)

# 暗角
for r in range(W, 0, -15):
    a = max(0, int(80 * (1 - r/(W*0.8))))
    fd.ellipse([cx-r, H//2-r, cx+r, H//2+r], fill=(0, 0, 0, a))

canvas = Image.alpha_composite(canvas, fx)

# ===== 最终调色 =====
print("  色调调整...")
cv_img = cv2.cvtColor(np.array(canvas), cv2.COLOR_RGBA2BGR)

# 增加蓝色调 + 提亮
lab = cv2.cvtColor(cv_img, cv2.COLOR_BGR2LAB).astype(np.float32)
l, a_ch, b_ch = cv2.split(lab)

# 提亮 (目标: 中心亮度从20提升到至少35)
l_mean = l.mean()
l = l * 1.4 + 8
l = np.clip(l, 0, 255)

# 增强细节对比度
clahe = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(8, 8))
l = clahe.apply(l.astype(np.uint8))

lab = cv2.merge([l.astype(np.float32), a_ch, b_ch])
lab[:, :, 1] = lab[:, :, 1] * 0.85  # 少红
lab[:, :, 2] = lab[:, :, 2] * 1.15  # 多蓝
lab = np.clip(lab, 0, 255).astype(np.uint8)
cv_img = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)

# 锐化
blur = cv2.GaussianBlur(cv_img, (0, 0), 0.8)
cv_img = cv2.addWeighted(cv_img, 1.4, blur, -0.4, 0)

# 对比度
cv_img = cv2.convertScaleAbs(cv_img, alpha=1.1, beta=3)

final = cv2.resize(cv_img, (W//2, H//2), interpolation=cv2.INTER_LANCZOS4)
cv2.imwrite(os.path.join(OUT_DIR, "flash_hero_v3.png"), final)

size = os.path.getsize(os.path.join(OUT_DIR, "flash_hero_v3.png"))
print(f"  -> flash_hero_v3.png ({W//2}x{H//2}, {size:,} bytes)")

# ===== 验证 =====
verify = cv2.imread(os.path.join(OUT_DIR, "flash_hero_v3.png"))
v_gray = cv2.cvtColor(verify, cv2.COLOR_BGR2GRAY)
v_edges = cv2.Canny(v_gray, 50, 150)
v_edge_ratio = cv2.countNonZero(v_edges) / (verify.shape[0] * verify.shape[1])
v_char = cv2.threshold(v_gray, 30, 255, cv2.THRESH_BINARY)[1]
v_char_ratio = cv2.countNonZero(v_char) / (verify.shape[0] * verify.shape[1])
v_center_bright = v_gray[verify.shape[0]//3:2*verify.shape[0]//3, verify.shape[1]//4:3*verify.shape[1]//4].mean()

print("\n=== 验证指标 ===")
print(f"  边缘密度: {v_edge_ratio:.1%} (目标 >2.0%)")
print(f"  角色占比: {v_char_ratio:.1%} (目标 >20%)")
print(f"  中心亮度: {v_center_bright:.0f} (目标 >35)")
print("=" * 60)
