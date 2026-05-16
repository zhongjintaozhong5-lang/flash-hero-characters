"""
精确重绘色 — 闪光奇侠配色方案映射
"""
import cv2
import numpy as np
import os

DIR = r"D:\flash-hero-characters"
img = cv2.imread(os.path.join(DIR, "wechat_improved.png"))
if img is None:
    img = cv2.imread(os.path.join(DIR, "wechat_input.png"))

h, w = img.shape[:2]
rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB).astype(np.float32)
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.float32)

# === 闪光奇侠配色方案 ===
PALETTE = {
    'dark':    (18, 14, 55),   # 深蓝紫 (主色/暗部)
    'mid':     (40, 45, 110),  # 中蓝紫 (过渡)
    'light':   (70, 80, 160),  # 亮蓝紫 (高光过渡)
    'gold_d':  (170, 130, 12), # 暗金
    'gold':    (215, 175, 28), # 金色
    'gold_l':  (245, 210, 60), # 亮金
    'skin':    (200, 160, 140),# 肤色 (如果角色有皮肤)
}

# === 基于亮度的颜色映射 ===
norm = gray / 255.0  # 0~1

# 暗部 → 深蓝紫
# 中暗部 → 中蓝紫
# 中亮部 → 蓝紫高光
# 极亮部 → 金色高光

result = np.zeros_like(rgb)

# 分层着色
# 暗部 (0-0.3): 深蓝紫
dark_mask = norm < 0.3
result[dark_mask] = PALETTE['dark']

# 中暗 (0.3-0.55): 过渡到中蓝紫
mid_dark = (norm >= 0.3) & (norm < 0.55)
t = (norm[mid_dark] - 0.3) / 0.25
result[mid_dark] = np.array([
    (1-t)*PALETTE['dark'][0] + t*PALETTE['mid'][0],
    (1-t)*PALETTE['dark'][1] + t*PALETTE['mid'][1],
    (1-t)*PALETTE['dark'][2] + t*PALETTE['mid'][2],
]).T

# 中亮 (0.55-0.75): 蓝紫 → 亮蓝紫
mid_light = (norm >= 0.55) & (norm < 0.75)
t = (norm[mid_light] - 0.55) / 0.2
result[mid_light] = np.array([
    (1-t)*PALETTE['mid'][0] + t*PALETTE['light'][0],
    (1-t)*PALETTE['mid'][1] + t*PALETTE['light'][1],
    (1-t)*PALETTE['mid'][2] + t*PALETTE['light'][2],
]).T

# 亮部 (0.75-0.9): 亮蓝紫 → 金
bright = (norm >= 0.75) & (norm < 0.9)
t = (norm[bright] - 0.75) / 0.15
result[bright] = np.array([
    (1-t)*PALETTE['light'][0] + t*PALETTE['gold'][0],
    (1-t)*PALETTE['light'][1] + t*PALETTE['gold'][1],
    (1-t)*PALETTE['light'][2] + t*PALETTE['gold'][2],
]).T

# 极亮 (>0.9): 金色区域
very_bright = norm >= 0.9
t = (norm[very_bright] - 0.9) / 0.1
result[very_bright] = np.array([
    (1-t)*PALETTE['gold'][0] + t*PALETTE['gold_l'][0],
    (1-t)*PALETTE['gold'][1] + t*PALETTE['gold_l'][1],
    (1-t)*PALETTE['gold'][2] + t*PALETTE['gold_l'][2],
]).T

result = np.clip(result, 0, 255).astype(np.uint8)

# 保存
result_bgr = cv2.cvtColor(result, cv2.COLOR_RGB2BGR)
out_path = os.path.join(DIR, "wechat_recolor.png")
cv2.imwrite(out_path, result_bgr)

# 指标
v_hsv = cv2.cvtColor(result, cv2.COLOR_RGB2HSV)
v_gray = cv2.cvtColor(result, cv2.COLOR_RGB2GRAY)
print(f"=== 重绘色完成 ===")
print(f"色相: {v_hsv[:,:,0].mean():.0f}")
print(f"饱和度: {v_hsv[:,:,1].mean():.0f}")
print(f"亮度: {v_hsv[:,:,2].mean():.0f}")
print(f"R-G: {np.corrcoef(result[:,:,0].ravel(), result[:,:,1].ravel())[0,1]:.3f}")
print(f"\n配色: 深蓝紫({PALETTE['dark']}) → 金({PALETTE['gold']})")
