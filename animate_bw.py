"""
黑白图动起来 — Ken Burns 慢速缩放 + 平移
"""
import cv2
import numpy as np
import os

DIR = r"D:\flash-hero-characters"
img = cv2.imread(os.path.join(DIR, "wechat_bw.png"), cv2.IMREAD_GRAYSCALE)
if img is None:
    print("Cannot read wechat_bw.png")
    exit(1)

h, w = img.shape
print(f"输入: {w}x{h}")

FPS = 30
DURATION = 8  # 秒
total_frames = FPS * DURATION

# 转为3通道以便输出彩色视频
img_color = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)

fourcc = cv2.VideoWriter_fourcc(*'mp4v')
out_path = os.path.join(DIR, "wechat_bw_animated.mp4")
video = cv2.VideoWriter(out_path, fourcc, FPS, (w, h))

for i in range(total_frames):
    t = i / total_frames  # 0→1

    # 缩放: 从 100% 到 108%
    scale = 1.0 + 0.08 * t
    # 平移: 缓慢向右上
    tx = int(w * 0.03 * t)
    ty = int(h * 0.02 * t)

    M = cv2.getRotationMatrix2D((w//2, h//2), 0, scale)
    M[0, 2] += tx
    M[1, 2] += ty

    frame = cv2.warpAffine(img_color, M, (w, h), borderMode=cv2.BORDER_REPLICATE)

    # 呼吸光: 亮度微变
    breathe = 1.0 + 0.03 * np.sin(t * 2 * np.pi * 0.5)
    frame = np.clip(frame * breathe, 0, 255).astype(np.uint8)

    video.write(frame)

video.release()
size_kb = os.path.getsize(out_path) // 1024
print(f"完成: {out_path} ({size_kb}KB, {DURATION}s, {FPS}fps)")
