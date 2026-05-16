"""
CogVideoX-2B 视频生成 v2 - 更稳定的 SSE 处理
"""
import json, os, requests, time

API_BASE = "https://zai-org-cogvideox-2b-space.hf.space/gradio_api"
OUT_DIR = r"D:\flash-hero-characters"

def generate_video(prompt, steps=50, guidance=6.0):
    payload = {"data": [prompt, steps, guidance]}
    print(f"提交生成请求...")
    print(f"Prompt: {prompt[:60]}...")
    resp = requests.post(f"{API_BASE}/call/generate", json=payload, timeout=30)
    resp.raise_for_status()
    event_id = resp.json()["event_id"]
    print(f"Event ID: {event_id}")

    # 立即连接 SSE
    sse_url = f"{API_BASE}/call/generate/{event_id}"
    print("等待生成...")
    t0 = time.time()

    with requests.get(sse_url, stream=True, timeout=300) as r:
        video_url = None
        for line in r.iter_lines(decode_unicode=True):
            if not line:
                continue
            if line.startswith('data: '):
                data_str = line[6:]
                if data_str == 'null':
                    continue
                try:
                    data = json.loads(data_str)
                    if isinstance(data, dict) and 'error' in data:
                        print(f"  Error: {data['error']}")
                        continue
                    if isinstance(data, list):
                        for item in data:
                            if isinstance(item, dict) and 'url' in item:
                                video_url = item['url']
                    if video_url:
                        break
                except json.JSONDecodeError:
                    pass

        if not video_url:
            print(f"失败 ({(time.time()-t0):.0f}s)")
            return None

        print(f"完成! ({(time.time()-t0):.0f}s)")
        vid_resp = requests.get(video_url, timeout=60)
        out_path = os.path.join(OUT_DIR, "flash_hero_story.mp4")
        with open(out_path, 'wb') as f:
            f.write(vid_resp.content)
        print(f"保存: {out_path} ({len(vid_resp.content)//1024}KB)")
        return out_path

generate_video(
    "A heroic anime superhero Flash Hero with dark navy-blue bodysuit, "
    "golden shoulder armor and chest star emblem, dark flowing cape, "
    "flying dynamically through a dramatic night cityscape with neon lights, "
    "cinematic motion, epic atmosphere, high quality anime animation"
)
