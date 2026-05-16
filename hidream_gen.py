"""
HiDream-O1 Image Generation for 闪光奇侠
"""
import json, os, sys, requests, time, re

API_BASE = "https://HiDream-ai-HiDream-O1-Image.hf.space/gradio_api"
OUT_DIR = r"D:\flash-hero-characters"

def generate(prompt, negative_prompt="", aspect_ratio="3:4",
             refine=True, seed=42, guidance=7.5):
    # Step 1: Start job
    payload = {
        "data": [prompt, aspect_ratio, negative_prompt, refine, seed, guidance]
    }
    print("[1/4] Submitting generation request...")
    resp = requests.post(f"{API_BASE}/call/_generate_wrapped", json=payload)
    resp.raise_for_status()
    event_id = resp.json()["event_id"]
    print(f"  Event ID: {event_id}")

    # Step 2: SSE stream
    print("[2/4] Waiting for generation...")
    url = f"{API_BASE}/call/_generate_wrapped/{event_id}"
    sse_resp = requests.get(url, stream=True)
    sse_resp.raise_for_status()

    # Use iter_lines for streaming
    last_data = None
    image_url = None
    t0 = time.time()

    for line in sse_resp.iter_lines():
        if not line:
            continue
        line = line.decode('utf-8', errors='replace')
        if line.startswith('data: '):
            data_str = line[6:]
            if data_str == 'null':
                continue
            try:
                data = json.loads(data_str)
                if isinstance(data, list) and len(data) > 0:
                    img_info = data[0]
                    if isinstance(img_info, dict) and 'url' in img_info:
                        image_url = img_info['url']
                        status = data[1] if len(data) > 1 else ""
                        print(f"  Image generated! ({time.time()-t0:.0f}s)")
                        print(f"  URL: {image_url}")
            except json.JSONDecodeError:
                pass

    if not image_url:
        print("ERROR: No image URL in response!")
        return None

    # Step 3: Download
    print("[3/4] Downloading image...")
    img_resp = requests.get(image_url)
    img_resp.raise_for_status()

    out_path = os.path.join(OUT_DIR, "flash_hero_hidream.png")
    with open(out_path, 'wb') as f:
        f.write(img_resp.content)
    print(f"  Saved: {out_path} ({len(img_resp.content)//1024}KB)")

    # Step 4: Analyze
    print("\n[4/4] Analysis:")
    analyze(out_path)

    return out_path

def analyze(path):
    import cv2
    import numpy as np

    img = cv2.imread(path)
    if img is None:
        print("  Cannot read image")
        return
    rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    corr = np.corrcoef(rgb[:,:,0].ravel(), rgb[:,:,1].ravel())[0,1]
    sat = hsv[:,:,1].mean()
    val = hsv[:,:,2].mean()
    lap = cv2.Laplacian(gray, cv2.CV_64F).var()

    dft = np.fft.fft2(gray.astype(np.float32))
    dft_s = np.fft.fftshift(dft)
    ml = np.zeros(gray.shape, dtype=np.uint8)
    cv2.circle(ml, (gray.shape[1]//2, gray.shape[0]//2), 30, 1, -1)
    low_pct = np.sum(np.abs(dft_s) * ml) / max(np.sum(np.abs(dft_s)), 1)

    print(f"  R-G: {corr:.3f} (target 0.83)")
    print(f"  Sat: {sat:.0f} (target 143)")
    print(f"  Brightness: {val:.0f} (target 65)")
    print(f"  Sharpness: {lap:.0f} (target 161)")
    print(f"  Low freq: {low_pct*100:.1f}% (target 19.4%)")
    print(f"  Size: {img.shape[1]}x{img.shape[0]}")

if __name__ == "__main__":
    prompt = sys.argv[1] if len(sys.argv) > 1 else (
        "Masterpiece cel-shaded anime illustration of Flash Hero (闪光奇侠), "
        "a superhero in dark navy-blue bodysuit with purple undertones, "
        "golden metal shoulder armor and golden chest emblem (five-pointed star), "
        "golden belt, dark flowing cape behind, cowled headpiece, "
        "bright cyan-blue glowing eyes, dynamic flying pose, "
        "right arm raised forward, dramatic rim lighting from upper-left, "
        "strong cel shading, dark shadows and bright highlights, "
        "rich saturated colors, clean sharp lines, cinematic contrast, "
        "character centered, dark atmospheric background"
    )
    generate(prompt)
