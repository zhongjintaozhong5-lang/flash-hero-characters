"""
本地 SD1.5 生成闪光奇侠
RTX 3050 4GB 可用 — FP16 + attention_slicing
"""
import torch, os, sys
from diffusers import StableDiffusionPipeline

OUT_DIR = r"D:\flash-hero-characters"

# SD 1.5 动漫模型 (4GB友好)
MODEL = "stablediffusionapi/anything-v5"  # 或 "gsdf/Counterfeit-V2.5"

print(f"[1/3] 加载模型: {MODEL}")
pipe = StableDiffusionPipeline.from_pretrained(
    MODEL,
    torch_dtype=torch.float16,
    safety_checker=None,  # 省~500MB
    requires_safety_checker=False,
)
pipe.enable_attention_slicing()  # 省~30% VRAM
pipe = pipe.to("cuda")

print(f"  VRAM: {torch.cuda.get_device_properties(0).total_memory/1024**3:.1f}GB")
print(f"  Free: {torch.cuda.mem_get_info()[0]/1024**3:.1f}GB")

prompt = (
    "masterpiece, best quality, cel shade, anime style, "
    "superhero, dark navy blue bodysuit with purple undertones, "
    "golden shoulder armor, golden chest star emblem, golden belt, "
    "dark flowing cape, dark hooded cowl, glowing cyan eyes, "
    "dynamic flying pose, dramatic lighting, volumetric shadows, "
    "dark background, high contrast, 1boy, solo"
)
negative = "ugly, deformed, blurry, low quality, bad anatomy, watermark, text, realistic, photo, 3d"

print("[2/3] 生成中...")
image = pipe(
    prompt,
    negative_prompt=negative,
    width=512,
    height=768,  # 接近 3:4
    num_inference_steps=25,
    guidance_scale=7.5,
    seed=42,
).images[0]

out_path = os.path.join(OUT_DIR, "flash_hero_local.png")
image.save(out_path)
print(f"[3/3] 保存: {out_path} ({os.path.getsize(out_path)//1024}KB)")
