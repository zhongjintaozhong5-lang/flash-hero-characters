"""
闪光奇侠故事视频 — 多场景生成 + 合成
"""
import json, os, requests, time, cv2
import numpy as np

API_BASE = "https://HiDream-ai-HiDream-O1-Image.hf.space/gradio_api"
OUT_DIR = r"D:\flash-hero-characters"
FPS = 30
SCENE_DURATION = 3  # 每场景秒数
TRANSITION_DURATION = 0.8  # 转场秒数

# ===== 故事场景 =====
SCENES = [
    # 场景1: 夜幕降临，英雄站立在屋顶
    "Masterpiece cel-shaded anime illustration of Flash Hero (闪光奇侠) standing heroically on a skyscraper rooftop at night, dark navy-blue bodysuit with purple undertones, golden shoulder armor, golden star emblem on chest, dark flowing cape billowing in wind, cowled headpiece, glowing cyan eyes, city skyline background with distant lights, dramatic moonlight, epic atmosphere, cinematic lighting",

    # 场景2: 飞行穿越城市
    "Masterpiece cel-shaded anime illustration of Flash Hero (闪光奇侠) flying dynamically through a futuristic city, dark navy-blue bodysuit with golden armor, cape streaming behind, arms outstretched forward, neon lights and skyscrapers blurring past, motion lines, speed effect, dramatic perspective looking up at hero, cinematic motion blur, epic action shot",

    # 场景3: 能量蓄力
    "Masterpiece cel-shaded anime illustration of Flash Hero (闪光奇侠) in a powerful stance on a rooftop, one arm raised with glowing golden energy gathering in hand, dark bodysuit with golden armor reflecting the light, cape swirling around, intense glowing cyan eyes, night sky with stars, dramatic rim lighting from the energy glow, epic atmosphere, cinematic composition",

    # 场景4: 俯冲攻击
    "Masterpiece cel-shaded anime illustration of Flash Hero (闪光奇侠) diving downward at high speed toward the viewer, dynamic perspective, dark bodysuit with golden accents, cape trailing upward, fists forward, glowing cyan eyes locked on target, city buildings far below, speed lines, dramatic action shot, intense energy aura around body, cinematic dynamic pose",

    # 场景5: 胜利姿态
    "Masterpiece cel-shaded anime illustration of Flash Hero (闪光奇侠) landing gracefully on a rooftop, one knee bent, cape settling around, golden star emblem glowing softly, first light of dawn breaking over city horizon behind, warm golden sunlight rimming the silhouette, heroic moment of calm after battle, inspirational atmosphere, cinematic epic wide shot",
]

def generate_scene(prompt, out_path):
    """调用 HiDream-O1 生成一张场景图"""
    payload = {"data": [prompt, "3:4", "", True, -1, 7.5]}
    try:
        resp = requests.post(f"{API_BASE}/call/_generate_wrapped", json=payload, timeout=30)
        resp.raise_for_status()
        event_id = resp.json()["event_id"]

        sse_url = f"{API_BASE}/call/_generate_wrapped/{event_id}"
        with requests.get(sse_url, stream=True, timeout=180) as r:
            for line in r.iter_lines(decode_unicode=True):
                if not line or not line.startswith('data: '):
                    continue
                data_str = line[6:]
                if data_str == 'null':
                    continue
                try:
                    data = json.loads(data_str)
                    if isinstance(data, list):
                        for item in data:
                            if isinstance(item, dict) and 'url' in item:
                                img_resp = requests.get(item['url'], timeout=60)
                                with open(out_path, 'wb') as f:
                                    f.write(img_resp.content)
                                return True
                except json.JSONDecodeError:
                    pass
        return False
    except Exception as e:
        print(f"  Error: {e}")
        return False

def create_video(scene_paths, out_path):
    """合成视频：每场景 SCENE_DURATION 秒 + 交叉淡入淡出转场"""
    print(f"\n合成视频...")
    frames = []
    target_h, target_w = 720, 474

    for path in scene_paths:
        img = cv2.imread(path)
        if img is None:
            print(f"  Cannot read {path}")
            continue
        img = cv2.resize(img, (target_w, target_h), interpolation=cv2.INTER_AREA)
        frames.append(img)

    if not frames:
        print("  No frames to process!")
        return

    n = len(frames)
    total_transition_frames = int(TRANSITION_DURATION * FPS)
    scene_frames = int(SCENE_DURATION * FPS)

    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    video = cv2.VideoWriter(out_path, fourcc, FPS, (target_w, target_h))

    for i in range(n):
        current = frames[i]
        next_img = frames[(i + 1) % n] if i < n - 1 else None

        # 场景静止帧 (减去转场部分)
        for f in range(scene_frames - total_transition_frames):
            video.write(current)

        # 交叉淡入淡出到下一场景
        if next_img is not None:
            for f in range(total_transition_frames):
                alpha = f / total_transition_frames
                blended = cv2.addWeighted(current, 1 - alpha, next_img, alpha, 0)
                video.write(blended)

    video.release()
    size_kb = os.path.getsize(out_path) // 1024
    print(f"  完成: {out_path} ({size_kb}KB, {n} scenes)")

def main():
    print("="*50)
    print("  闪光奇侠 · 故事视频")
    print("="*50)

    scene_files = []
    for i, prompt in enumerate(SCENES):
        out = os.path.join(OUT_DIR, f"scene_{i+1}.png")
        print(f"\n[{i+1}/{len(SCENES)}] 生成场景...")
        t0 = time.time()
        ok = generate_scene(prompt, out)
        if ok:
            scene_files.append(out)
            size = os.path.getsize(out)//1024
            print(f"  场景{i+1}完成 ({time.time()-t0:.0f}s, {size}KB)")
        else:
            print(f"  场景{i+1}失败!")

    if len(scene_files) >= 2:
        out_video = os.path.join(OUT_DIR, "flash_hero_story.mp4")
        create_video(scene_files, out_video)
    else:
        print("场景太少，无法合成视频")

if __name__ == "__main__":
    main()
