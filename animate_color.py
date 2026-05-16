"""
彩色版角色动画 + 粒子特效 + 动态光影
"""
import cv2
import numpy as np
import os, random

DIR = r"D:\flash-hero-characters"
img = cv2.imread(os.path.join(DIR, "wechat_improved.png"))
if img is None:
    img = cv2.imread(os.path.join(DIR, "wechat_input.png"))

h, w = img.shape[:2]
img_f = img.astype(np.float32)

FPS = 24
DURATION = 8
total = FPS * DURATION

# 坐标
map_x_base, map_y_base = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
y_norm = map_y_base / h
x_norm = map_x_base / w

# 角色mask
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
_, mask = cv2.threshold(gray, 30, 255, cv2.THRESH_BINARY)
mask_f = mask.astype(np.float32) / 255.0
# 边缘
edges = cv2.Canny(gray, 50, 150)
edge_f = edges.astype(np.float32) / 255.0
edge_f = cv2.GaussianBlur(edge_f, (5,5), 0)

# === 粒子 ===
NUM_PARTICLES = 60
particles = []
for _ in range(NUM_PARTICLES):
    particles.append({
        'x': random.uniform(0, w),
        'y': random.uniform(0, h),
        'vx': random.uniform(-0.3, 0.3),
        'vy': random.uniform(-0.5, -0.1),
        'size': random.uniform(1, 3),
        'life': random.uniform(0.5, 1.0),
        'max_life': random.uniform(1.0, 3.0),
        'brightness': random.uniform(0.3, 1.0),
        'color': random.choice([(255,200,100), (255,150,50), (200,200,255), (255,100,150)]),
    })

fourcc = cv2.VideoWriter_fourcc(*'mp4v')
out_path = os.path.join(DIR, "wechat_color_alive.mp4")
video = cv2.VideoWriter(out_path, fourcc, FPS, (w, h))

print(f"生成 {total} 帧...")
for n in range(total):
    t = n / FPS

    # === 1. 网格变形 ===
    sway = 6 * np.sin(t * 1.8) * (y_norm ** 1.5) + 3 * np.sin(t * 3.5 + map_y_base * 0.05)
    breathe_y = 1.5 * np.sin(t * 2.2) * (1 - y_norm)
    wave = 2 * np.sin(t * 1.2 + map_x_base * 0.02 + map_y_base * 0.03)
    map_x = map_x_base + sway + wave
    map_y = map_y_base + breathe_y
    frame = cv2.remap(img_f, map_x, map_y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

    # === 2. 动态光影 ===
    # 扫光
    light_angle = t * 0.15
    light_dir_x = np.cos(light_angle)
    light_dir_y = np.sin(light_angle)
    light_pos = (x_norm * light_dir_x + y_norm * light_dir_y + t * 0.1) % 1.0
    sweep_light = np.exp(-((light_pos - 0.3) ** 2) / 0.02) * 0.25

    # 轮廓光 (暖色)
    rim_pulse = 0.5 + 0.5 * np.sin(t * 1.5)
    rim_light = edge_f * rim_pulse * 0.3

    # 环境光呼吸
    ambient = 1.0 + 0.05 * np.sin(t * 1.2)

    # 顶光
    top_angle = 0.5 + 0.3 * np.sin(t * 0.3)
    top_light = (1 - y_norm) * top_angle * 0.12

    light_overlay = sweep_light + rim_light + top_light
    light_overlay_3ch = np.stack([light_overlay]*3, axis=2)
    frame = frame * (ambient + light_overlay_3ch * 0.5)
    frame = np.clip(frame, 0, 255)

    # === 3. 粒子 ===
    particle_overlay = np.zeros((h, w, 3), dtype=np.float32)
    for p in particles:
        p['x'] += p['vx'] + np.sin(t * 0.5 + p['y'] * 0.01) * 0.2
        p['y'] += p['vy']
        p['life'] -= 1.0 / FPS

        if p['life'] <= 0 or p['y'] < -10:
            p['x'] = random.uniform(0, w)
            p['y'] = h + random.uniform(0, 20)
            p['vx'] = random.uniform(-0.3, 0.3)
            p['vy'] = random.uniform(-0.8, -0.2)
            p['life'] = p['max_life'] = random.uniform(1.0, 3.0)
            p['size'] = random.uniform(1, 3)
            p['brightness'] = random.uniform(0.3, 1.0)
            p['color'] = random.choice([(255,200,100), (255,150,50), (200,200,255), (255,100,150)])

        px, py = int(p['x']), int(p['y'])
        if 0 <= px < w and 0 <= py < h:
            life_ratio = max(0, p['life'] / p['max_life'])
            alpha = life_ratio * p['brightness'] * 0.5
            c = p['color']
            size = max(1, int(p['size'] * life_ratio))
            cv2.circle(particle_overlay, (px, py), size, (c[2]*alpha, c[1]*alpha, c[0]*alpha), -1)

    particle_overlay = cv2.GaussianBlur(particle_overlay, (0, 0), 2)
    frame += particle_overlay
    frame = np.clip(frame, 0, 255).astype(np.uint8)

    video.write(frame)

video.release()
size = os.path.getsize(out_path) // 1024
print(f"完成: {out_path} ({size}KB, {DURATION}s)")
