"""
CogVideoX-2B 视频生成
"""
import json, os, sys, requests, time, re

API_BASE = "https://zai-org-cogvideox-2b-space.hf.space/gradio_api"
OUT_DIR = r"D:\flash-hero-characters"

def generate_video(prompt, steps=50, guidance=6.0):
    # Step 1: Start job
    payload = {"data": [prompt, steps, guidance]}
    print(f"[1/3] 提交视频生成请求...")
    print(f"  Prompt: {prompt[:80]}...")
    resp = requests.post(f"{API_BASE}/call/generate", json=payload)
    resp.raise_for_status()
    event_id = resp.json()["event_id"]
    print(f"  Event ID: {event_id}")

    # Step 2: SSE stream
    print("[2/3] 等待生成... (可能需 2-5 分钟)")
    url = f"{API_BASE}/call/generate/{event_id}"
    sse_resp = requests.get(url, stream=True)
    sse_resp.raise_for_status()

    video_url = None
    t0 = time.time()
    last_log = 0

    for line in sse_resp.iter_lines():
        if not line:
            continue
        line = line.decode('utf-8', errors='replace')

        elapsed = time.time() - t0
        if elapsed - last_log > 15:
            print(f"  等待中... {elapsed:.0f}s")
            last_log = elapsed

        if line.startswith('data: '):
            data_str = line[6:]
            if data_str == 'null':
                continue
            try:
                data = json.loads(data_str)
                if isinstance(data, list):
                    for item in data:
                        if isinstance(item, dict) and 'url' in item:
                            video_url = item['url']
                            print(f"\n  视频生成完成! ({time.time()-t0:.0f}s)")
            except json.JSONDecodeError:
                pass

    if not video_url:
        print("ERROR: No video URL in response!")
        return None

    # Step 3: Download
    print("[3/3] 下载视频...")
    vid_resp = requests.get(video_url)
    vid_resp.raise_for_status()

    out_path = os.path.join(OUT_DIR, "flash_hero_story.mp4")
    with open(out_path, 'wb') as f:
        f.write(vid_resp.content)
    print(f"  保存: {out_path} ({len(vid_resp.content)//1024}KB)")

    return out_path

if __name__ == "__main__":
    story = (
        "A heroic anime superhero Flash Hero with dark navy-blue bodysuit, "
        "golden armor and flowing cape, flying dynamically through a dramatic night cityscape, "
        "cinematic motion, epic atmosphere, anime style, high quality animation"
    )
    if len(sys.argv) > 1:
        story = sys.argv[1]
    generate_video(story)
