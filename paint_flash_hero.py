"""
闪光奇侠 · 模拟手绘引擎
用代码模拟真实的绘画过程：起稿→上色→细化→打光
"""
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import os, math, random

OUT_DIR = r"D:\flash-hero-characters"
W, H = 474, 720

random.seed(42)
np.random.seed(42)

print("=" * 60)
print("  闪光奇侠 · 模拟手绘引擎")
print("=" * 60)

# =============================================
# 创建一个新的画布
# =============================================
canvas = Image.new('RGB', (W, H), (5, 5, 10))
draw = ImageDraw.Draw(canvas)

# =============================================
# STEP 1: 打稿 - 人体结构轮廓
# =============================================
print("\n[1/6] 打稿 · 人体结构...")

sketch = Image.new('RGB', (W, H), (5, 5, 10))
sketch_draw = ImageDraw.Draw(sketch)

# 用半透明线条画出人体结构
def brush_line(d, pts, color, width):
    """模拟手绘线条 - 带抖动"""
    if len(pts) < 2: return
    for i in range(len(pts)-1):
        jitter = random.uniform(-0.5, 0.5)
        d.line([pts[i], pts[i+1]], fill=color, width=width)
        # 模拟手抖
        d.line([
            (pts[i][0]+jitter, pts[i][1]+jitter),
            (pts[i+1][0]+jitter, pts[i+1][1]+jitter)
        ], fill=color, width=max(1, width-1))

# 头部
head_c = (237, 165)
sketch_draw.ellipse([head_c[0]-30, head_c[1]-35, head_c[0]+30, head_c[1]+30],
                    outline=(40, 40, 80), width=2)

# 身体（倒三角）
body_top = 200
body_bottom = 530
body_cx = 237
shoulder_w = 80
waist_w = 45

# 躯干轮廓
torso_pts = [
    (body_cx - shoulder_w, body_top),
    (body_cx + shoulder_w, body_top),
    (body_cx + waist_w, body_bottom),
    (body_cx - waist_w, body_bottom),
]
sketch_draw.polygon(torso_pts, outline=(40, 40, 80), width=2)

# 肩膀 - 左
sketch_draw.arc([body_cx - 100, body_top - 10, body_cx - 30, body_top + 40],
                -20, 160, fill=(40, 40, 80), width=2)
# 肩膀 - 右
sketch_draw.arc([body_cx + 30, body_top - 10, body_cx + 100, body_top + 40],
                20, 200, fill=(40, 40, 80), width=2)

# 手臂
# 左臂叉腰姿势
arm_pts_left = [(body_cx - 80, body_top + 15), (body_cx - 95, body_top + 80),
                (body_cx - 75, body_top + 130), (body_cx - 55, body_top + 100)]
brush_line(sketch_draw, arm_pts_left, (40, 40, 80), 2)

# 右臂指天（蓄闪电）
arm_pts_right = [(body_cx + 80, body_top + 15), (body_cx + 100, body_top + 60),
                 (body_cx + 95, body_top + 10), (body_cx + 85, body_top - 40)]
brush_line(sketch_draw, arm_pts_right, (40, 40, 80), 2)

# 腿
leg_pts_left = [(body_cx - 20, body_bottom), (body_cx - 30, body_bottom + 80),
                (body_cx - 25, body_bottom + 150)]
leg_pts_right = [(body_cx + 20, body_bottom), (body_cx + 30, body_bottom + 80),
                 (body_cx + 25, body_bottom + 150)]
brush_line(sketch_draw, leg_pts_left, (40, 40, 80), 2)
brush_line(sketch_draw, leg_pts_right, (40, 40, 80), 2)

# 披风 - 飘动
cape_pts_left = [(body_cx - 75, body_top), (body_cx - 100, body_top + 150),
                 (body_cx - 85, body_top + 300), (body_cx - 60, body_top + 400)]
cape_pts_right = [(body_cx + 75, body_top), (body_cx + 100, body_top + 150),
                  (body_cx + 110, body_top + 300), (body_cx + 80, body_top + 400)]
brush_line(sketch_draw, cape_pts_left, (40, 30, 60), 3)
brush_line(sketch_draw, cape_pts_right, (40, 30, 60), 3)

sketch.save(os.path.join(OUT_DIR, "paint_01_sketch.png"))
print("  -> paint_01_sketch.png (人体结构线稿)")

# =============================================
# STEP 2: 底色铺色（大色块）
# =============================================
print("\n[2/6] 铺色 · 底色填充...")

base = Image.new('RGB', (W, H), (5, 5, 15))
base_draw = ImageDraw.Draw(base)

# 披风底色 - 深蓝黑
cape_left = [(body_cx - 75, body_top), (body_cx - 110, body_top + 200),
             (body_cx - 90, body_top + 350), (body_cx - 55, body_top + 430),
             (body_cx - 20, body_top + 440), (body_cx + 20, body_top + 440),
             (body_cx + 55, body_top + 430), (body_cx + 90, body_top + 350),
             (body_cx + 110, body_top + 200), (body_cx + 75, body_top),
             (body_cx + 40, body_top - 10), (body_cx - 40, body_top - 10)]
base_draw.polygon(cape_left, fill=(8, 6, 20))

# 战衣底色 - 深蓝
suit = [(body_cx - 75, body_top), (body_cx + 75, body_top),
        (body_cx + 45, body_bottom), (body_cx - 45, body_bottom)]
base_draw.polygon(suit, fill=(12, 12, 45))

# 腿底色
base_draw.polygon([(body_cx - 22, body_bottom), (body_cx + 22, body_bottom),
                    (body_cx + 28, body_bottom + 80), (body_cx + 24, body_bottom + 150),
                    (body_cx + 10, body_bottom + 155), (body_cx - 10, body_bottom + 155),
                    (body_cx - 24, body_bottom + 150), (body_cx - 28, body_bottom + 80)],
                   fill=(10, 10, 40))

# 手臂底色
base_draw.polygon([arm_pts_left[0], arm_pts_left[1], arm_pts_left[2], arm_pts_left[3],
                    (arm_pts_left[3][0]-15, arm_pts_left[3][1]+10),
                    (arm_pts_left[2][0]-15, arm_pts_left[2][1]+10),
                    (arm_pts_left[1][0]-10, arm_pts_left[1][1]+10)],
                   fill=(10, 10, 40))

# 头部底色
base_draw.ellipse([head_c[0]-28, head_c[1]-33, head_c[0]+28, head_c[1]+28],
                   fill=(10, 10, 35))

base.save(os.path.join(OUT_DIR, "paint_02_base.png"))
print("  -> paint_02_base.png (底色铺色)")

# =============================================
# STEP 3: 模拟喷枪上色 - 用半径渐变的软圆
# =============================================
print("\n[3/6] 喷枪 · 明暗过渡...")

shaded = base.copy()

def airbrush(img, cx, cy, radius, color, strength=0.3):
    """模拟喷枪 - 用渐变圆"""
    temp = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    t_draw = ImageDraw.Draw(temp)
    for r in range(radius, 0, -1):
        alpha = int(strength * 255 * (1 - r/radius))
        if alpha <= 0: continue
        t_draw.ellipse([cx-r, cy-r, cx+r, cy+r],
                       fill=(*color, alpha))
    return Image.alpha_composite(img.convert('RGBA'), temp)

# 左肩阴影
shaded = airbrush(shaded, body_cx-65, body_top+25, 60, (0, 0, 30), 0.3)
# 右肩高光
shaded = airbrush(shaded, body_cx+70, body_top+20, 50, (40, 30, 80), 0.2)
# 胸部高光（中间偏左）
shaded = airbrush(shaded, body_cx-10, body_top+60, 70, (30, 25, 75), 0.25)
# 腹部阴影
shaded = airbrush(shaded, body_cx, body_top+160, 80, (0, 0, 20), 0.3)
# 腿外侧高光
shaded = airbrush(shaded, body_cx-30, body_bottom+50, 50, (20, 20, 60), 0.2)
shaded = airbrush(shaded, body_cx+30, body_bottom+50, 50, (20, 20, 60), 0.2)
# 右臂（抬起的）高光
shaded = airbrush(shaded, body_cx+90, body_top+30, 45, (30, 25, 70), 0.25)
# 头顶天光
shaded = airbrush(shaded, head_c[0], head_c[1]-20, 40, (30, 25, 65), 0.2)
# 下巴阴影
shaded = airbrush(shaded, head_c[0], head_c[1]+20, 35, (0, 0, 20), 0.3)
# 披风下部阴影
shaded = airbrush(shaded, body_cx, body_top+350, 100, (0, 0, 10), 0.2)

shaded = shaded.convert('RGB')

# 边缘柔化
shaded = shaded.filter(ImageFilter.GaussianBlur(radius=2))

cv2.imwrite(os.path.join(OUT_DIR, "paint_03_shading.png"),
            cv2.cvtColor(np.array(shaded), cv2.COLOR_RGB2BGR))
print("  -> paint_03_shading.png (明暗过渡)")

# =============================================
# STEP 4: 金色甲片 + 金属镶边
# =============================================
print("\n[4/6] 细化 · 金色装甲...")

detailed = shaded.copy()
det_draw = ImageDraw.Draw(detailed)

gold = (220, 180, 40)
gold_light = (255, 220, 80)
gold_dark = (150, 110, 20)

# 肩甲 - 左
det_draw.polygon([(body_cx-75, body_top-5), (body_cx-55, body_top-5),
                   (body_cx-50, body_top+35), (body_cx-65, body_top+40),
                   (body_cx-80, body_top+25)], fill=(0,0,0,0), outline=gold, width=3)

# 肩甲 - 右
det_draw.polygon([(body_cx+75, body_top-5), (body_cx+55, body_top-5),
                   (body_cx+50, body_top+35), (body_cx+65, body_top+40),
                   (body_cx+80, body_top+25)], fill=(0,0,0,0), outline=gold, width=3)

# 胸甲金边
det_draw.arc([body_cx-45, body_top+30, body_cx+45, body_top+90],
             180, 0, fill=gold, width=2)

# 腰带
det_draw.rectangle([body_cx-40, body_bottom-10, body_cx+40, body_bottom+5],
                    outline=gold, width=3)
# 腰带扣
det_draw.rectangle([body_cx-8, body_bottom-8, body_cx+8, body_bottom+3],
                    fill=gold, outline=gold_light, width=1)

# 手腕金环 - 左
det_draw.rectangle([body_cx-75, body_top+125, body_cx-60, body_top+135],
                    fill=gold_dark, outline=gold, width=1)
# 手腕金环 - 右
det_draw.rectangle([body_cx+85, body_top-35, body_cx+100, body_top-25],
                    fill=gold_dark, outline=gold, width=1)

# 靴子金边
det_draw.line([(body_cx-26, body_bottom+145), (body_cx+26, body_bottom+145)],
              fill=gold, width=3)
det_draw.line([(body_cx-24, body_bottom+148), (body_cx+24, body_bottom+148)],
              fill=gold_light, width=1)

cv2.imwrite(os.path.join(OUT_DIR, "paint_04_gold_armor.png"),
            cv2.cvtColor(np.array(detailed), cv2.COLOR_RGB2BGR))
print("  -> paint_04_gold_armor.png (金色装甲细化)")

# =============================================
# STEP 5: 闪电星徽 + 发光效果
# =============================================
print("\n[5/6] 闪电星徽...")

emblem = detailed.copy()
emb_draw = ImageDraw.Draw(emblem)

cx, cy = body_cx, body_top + 90

# 外发光
for r in range(30, 0, -1):
    alpha = int(8 * (1 - r/30))
    if alpha <= 0: continue
    emb_draw.ellipse([cx-r, cy-r, cx+r, cy+r],
                     fill=(255, 200, 50, alpha))

# 金色圆形底座
emb_draw.ellipse([cx-22, cy-22, cx+22, cy+22], fill=(180, 130, 20))
emb_draw.ellipse([cx-20, cy-20, cx+20, cy+20], fill=(200, 155, 30))

# 五角星
star_size = 18
points = []
for i in range(10):
    angle = -90 + i * 36
    r = star_size if i % 2 == 0 else star_size * 0.4
    px = cx + r * math.cos(math.radians(angle))
    py = cy + r * math.sin(math.radians(angle))
    points.append((px, py))
emb_draw.polygon(points, fill=(255, 215, 0))

# 闪电 (从星星向上)
flash_pts = [
    (cx-3, cy-8), (cx+5, cy-3), (cx+2, cy+4),
    (cx+10, cy+7), (cx-1, cy+12), (cx+2, cy+5),
    (cx-4, cy+2)
]
emb_draw.polygon(flash_pts, fill=(255, 235, 80))

# 高光
emb_draw.ellipse([cx-7, cy-15, cx-2, cy-8], fill=(255, 245, 200))

cv2.imwrite(os.path.join(OUT_DIR, "paint_05_emblem.png"),
            cv2.cvtColor(np.array(emblem), cv2.COLOR_RGB2BGR))
print("  -> paint_05_emblem.png (闪电星徽)")

# =============================================
# STEP 6: 最终打光 + 氛围
# =============================================
print("\n[6/6] 最终打光 · 闪电氛围...")

final = emblem.copy()
final_draw = ImageDraw.Draw(final)

# 金色边缘光 (从右上)
rim_light = Image.new('RGBA', (W, H), (0, 0, 0, 0))
rim_draw = ImageDraw.Draw(rim_light)

# 右臂边缘光
rim_draw.line([(body_cx+78, body_top-5), (body_cx+100, body_top-40)],
              fill=(255, 200, 50, 60), width=8)
rim_draw.line([(body_cx+100, body_top-40), (body_cx+85, body_top-35)],
              fill=(255, 200, 50, 40), width=6)

# 头部边缘光
rim_draw.arc([head_c[0]+20, head_c[1]-30, head_c[0]+40, head_c[1]+10],
             270, 30, fill=(255, 200, 50, 40), width=5)
rim_draw.arc([head_c[0]+22, head_c[1]-28, head_c[0]+38, head_c[1]+8],
             280, 20, fill=(255, 220, 80, 30), width=3)

# 肩膀边缘光
rim_draw.arc([body_cx+50, body_top-15, body_cx+90, body_top+40],
             310, 30, fill=(255, 200, 50, 50), width=6)

final = Image.alpha_composite(final.convert('RGBA'), rim_light).convert('RGB')

# 闪电特效
lightning = Image.new('RGBA', (W, H), (0, 0, 0, 0))
ltn_draw = ImageDraw.Draw(lightning)

def draw_bolt(d, x1, y1, x2, y2, color, width, segments=12, jitter=8):
    """画一道曲折闪电"""
    pts = [(x1, y1)]
    for i in range(1, segments):
        t = i / segments
        x = x1 + (x2-x1)*t + random.randint(-jitter, jitter)
        y = y1 + (y2-y1)*t + random.randint(-jitter, jitter)
        pts.append((x, y))
    pts.append((x2, y2))
    for i in range(len(pts)-1):
        d.line([pts[i], pts[i+1]], fill=color, width=width)
        # 外层发光
        if width > 1:
            d.line([pts[i], pts[i+1]], fill=(255, 200, 50, 80), width=width+4)

# 从右手发出闪电指向天空
draw_bolt(ltn_draw, body_cx+95, body_top-35, body_cx+120, body_top-120,
          (255, 220, 60, 200), 3)
draw_bolt(ltn_draw, body_cx+95, body_top-35, body_cx+150, body_top-80,
          (255, 200, 30, 150), 2)
draw_bolt(ltn_draw, body_cx+95, body_top-35, body_cx+60, body_top-140,
          (255, 200, 30, 120), 1)

# 背景微弱闪电
draw_bolt(ltn_draw, 100, 100, 150, 50, (200, 180, 100, 30), 1, segments=8, jitter=5)
draw_bolt(ltn_draw, 380, 150, 420, 80, (200, 180, 100, 20), 1, segments=8, jitter=5)

final = Image.alpha_composite(final.convert('RGBA'), lightning).convert('RGB')

# 最终的氛围雾
fog = Image.new('RGB', (W, H), (0, 0, 0))
for y in range(H):
    t = y / H
    fog_val = int(10 * (1 - abs(t - 0.8) * 3))
    for x in range(W):
        if random.random() < 0.05:
            pass  # subtle noise

# 暗角
vignette = Image.new('RGB', (W, H), (0, 0, 0))
vig_draw = ImageDraw.Draw(vignette)
for r in range(350, 0, -10):
    alpha = int(3 * (1 - r/350))
    if alpha <= 0: continue
    vig_draw.ellipse([W//2-r, H//2-r, W//2+r, H//2+r],
                     fill=(0, 0, 0, alpha))
vignette = vignette.filter(ImageFilter.GaussianBlur(radius=20))

final = Image.blend(final, vignette, 0.15)

# 微锐化增强细节
final = final.filter(ImageFilter.UnsharpMask(radius=1.5, percent=50, threshold=5))

final.save(os.path.join(OUT_DIR, "flash_hero_painted.png"), quality=95)
print("  -> flash_hero_painted.png (最终完成)")

# ===== 完成 =====
print("\n" + "=" * 60)
print("  闪光奇侠 · 手绘模拟完成!")
print("=" * 60)
import os.path
files = [
    "paint_01_sketch.png",
    "paint_02_base.png",
    "paint_03_shading.png",
    "paint_04_gold_armor.png",
    "paint_05_emblem.png",
    "flash_hero_painted.png",
]
for f in files:
    path = os.path.join(OUT_DIR, f)
    if os.path.exists(path):
        size = os.path.getsize(path)
        print(f"  {f:35s} {size:>8,d} bytes")
