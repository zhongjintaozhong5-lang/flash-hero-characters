"""
闪光奇侠项目总结 PPT
"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
import os

DIR = r"D:\flash-hero-characters"
prs = Presentation()
prs.slide_width = Inches(13.33)
prs.slide_height = Inches(7.5)

# ===== 配色 =====
BG_DARK = RGBColor(0x0D, 0x0D, 0x1A)
BG_CARD = RGBColor(0x1A, 0x1A, 0x2E)
GOLD = RGBColor(0xF5, 0xA0, 0x00)
BLUE = RGBColor(0x40, 0x60, 0xFF)
GRAY = RGBColor(0x88, 0x88, 0x99)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GREEN = RGBColor(0x44, 0xCC, 0x44)
RED_ = RGBColor(0xFF, 0x44, 0x44)
DARK_BG = RGBColor(0x12, 0x12, 0x24)
BLUE_ACCENT = RGBColor(0x50, 0x80, 0xFF)

def set_bg(slide, color=BG_DARK):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color

def add_shape(slide, left, top, width, height, color, alpha=None):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    shape.shadow.inherit = False
    return shape

def add_text(slide, text, left, top, width, height, size=18, bold=False, color=WHITE, align=PP_ALIGN.LEFT, font_name="Microsoft YaHei"):
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(size)
    p.font.bold = bold
    p.font.color.rgb = color
    p.font.name = font_name
    p.alignment = align
    return txBox

def add_bullet_text(slide, items, left, top, width, height, size=14, color=GRAY):
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = item
        p.font.size = Pt(size)
        p.font.color.rgb = color
        p.font.name = "Microsoft YaHei"
        p.space_after = Pt(6)
    return txBox

def add_image_safe(slide, path, left, top, width, height=None):
    if os.path.exists(path):
        if height:
            slide.shapes.add_picture(path, left, top, width, height)
        else:
            slide.shapes.add_picture(path, left, top, width)

def add_metric_box(slide, label, value, left, top, status="good"):
    """status: good, bad, neutral"""
    colors = {"good": GREEN, "bad": RED_, "neutral": GOLD}
    c = colors.get(status, GRAY)
    box = add_shape(slide, left, top, Inches(1.8), Inches(0.9), BG_CARD)
    add_text(slide, value, left + Inches(0.1), top + Inches(0.05), Inches(1.6), Inches(0.5),
             size=24, bold=True, color=c, align=PP_ALIGN.CENTER)
    add_text(slide, label, left + Inches(0.1), top + Inches(0.5), Inches(1.6), Inches(0.4),
             size=11, color=GRAY, align=PP_ALIGN.CENTER)

# ================================================================
# Slide 1: 封面
# ================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])  # blank
set_bg(slide)
add_text(slide, "闪光奇侠", Inches(1), Inches(1.5), Inches(6), Inches(1.5),
         size=64, bold=True, color=GOLD)
add_text(slide, "Flash Hero — AI角色生成项目总结", Inches(1), Inches(2.8), Inches(6), Inches(0.8),
         size=24, color=GRAY)
add_text(slide, "v4 → v5 → v6  进化之路", Inches(1), Inches(3.6), Inches(6), Inches(0.6),
         size=18, color=BLUE)

add_text(slide, "2026.05", Inches(1), Inches(5.0), Inches(3), Inches(0.5),
         size=14, color=GRAY)

# 装饰线
add_shape(slide, Inches(1), Inches(4.3), Inches(3), Inches(0.04), GOLD)

# 右侧占位图
add_image_safe(slide, os.path.join(DIR, "flash_hero_v6_small.png"),
               Inches(7.5), Inches(1.5), Inches(4.5), Inches(5.0))

# ================================================================
# Slide 2: 项目概述
# ================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_bg(slide)
add_text(slide, "项目概述", Inches(0.8), Inches(0.5), Inches(6), Inches(0.8),
         size=36, bold=True, color=GOLD)
add_shape(slide, Inches(0.8), Inches(1.2), Inches(2), Inches(0.04), GOLD)

items = [
    "目标: 生成高质量的二次元风格超级英雄「闪光奇侠」角色图",
    "挑战: RTX 3050 4GB VRAM 无法本地运行大模型",
    "方案: 手工渲染管线(v4/v5) → 云端AI API (v6 HiDream-O1)",
    "成果: 1728×2304 高清角色图，指标接近参考值",
]
add_bullet_text(slide, items, Inches(0.8), Inches(1.6), Inches(7), Inches(3), size=16, color=WHITE)

# 技术栈卡片
techs = [
    ("Python/OpenCV", "渲染管线"),
    ("HiDream-O1 API", "AI生图"),
    ("FFmpeg/OpenCV", "视频合成"),
    ("MCP协议", "工具集成"),
]
for i, (name, desc) in enumerate(techs):
    x = Inches(0.8) + Inches(3.1) * (i % 2)
    y = Inches(4.5) + Inches(1.1) * (i // 2)
    add_shape(slide, x, y, Inches(2.8), Inches(0.9), BG_CARD)
    add_text(slide, name, x + Inches(0.15), y + Inches(0.1), Inches(2.5), Inches(0.4),
             size=15, bold=True, color=BLUE)
    add_text(slide, desc, x + Inches(0.15), y + Inches(0.5), Inches(2.5), Inches(0.3),
             size=12, color=GRAY)

# ================================================================
# Slide 3: 版本对比 v4 vs v5 vs v6
# ================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_bg(slide)
add_text(slide, "版本进化", Inches(0.8), Inches(0.3), Inches(6), Inches(0.7),
         size=36, bold=True, color=GOLD)
add_shape(slide, Inches(0.8), Inches(0.9), Inches(2), Inches(0.04), GOLD)

# v4
add_shape(slide, Inches(0.5), Inches(1.3), Inches(3.8), Inches(5.8), BG_CARD)
add_text(slide, "v4  混合渲染", Inches(0.7), Inches(1.4), Inches(3.5), Inches(0.5),
         size=18, bold=True, color=BLUE)
add_metric_box(slide, "R-G", "0.835", Inches(0.7), Inches(1.9), "good")
add_metric_box(slide, "亮度", "66", Inches(2.7), Inches(1.9), "good")
add_metric_box(slide, "饱和度", "142", Inches(0.7), Inches(3.0), "good")
add_metric_box(slide, "清晰度", "146", Inches(2.7), Inches(3.0), "good")
add_text(slide, "多边形铺色 + 色彩抖动噪声\n指标完美但视觉有塑料感",
         Inches(0.7), Inches(4.1), Inches(3.3), Inches(1.0), size=12, color=GRAY)
add_image_safe(slide, os.path.join(DIR, "flash_hero_v4.png"),
               Inches(0.7), Inches(5.2), Inches(3.2), Inches(1.8))

# v5
add_shape(slide, Inches(4.7), Inches(1.3), Inches(3.8), Inches(5.8), BG_CARD)
add_text(slide, "v5  赛璐珞+画布", Inches(4.9), Inches(1.4), Inches(3.5), Inches(0.5),
         size=18, bold=True, color=RED_)
add_metric_box(slide, "R-G", "0.994", Inches(4.9), Inches(1.9), "bad")
add_metric_box(slide, "亮度", "41", Inches(6.9), Inches(1.9), "bad")
add_metric_box(slide, "饱和度", "153", Inches(4.9), Inches(3.0), "neutral")
add_metric_box(slide, "清晰度", "651", Inches(6.9), Inches(3.0), "bad")
add_text(slide, "距离场阴影 + 高光 + 画布纹理\n试图增加立体感但过暗过锐",
         Inches(4.9), Inches(4.1), Inches(3.3), Inches(1.0), size=12, color=GRAY)
add_image_safe(slide, os.path.join(DIR, "flash_hero_v5.png"),
               Inches(4.9), Inches(5.2), Inches(3.2), Inches(1.8))

# v6
add_shape(slide, Inches(8.9), Inches(1.3), Inches(3.8), Inches(5.8), BG_CARD)
add_text(slide, "v6  HiDream-O1 AI", Inches(9.1), Inches(1.4), Inches(3.5), Inches(0.5),
         size=18, bold=True, color=GREEN)
add_metric_box(slide, "R-G", "0.948", Inches(9.1), Inches(1.9), "neutral")
add_metric_box(slide, "亮度", "63", Inches(11.1), Inches(1.9), "good")
add_metric_box(slide, "饱和度", "141", Inches(9.1), Inches(3.0), "good")
add_metric_box(slide, "清晰度", "260", Inches(11.1), Inches(3.0), "neutral")
add_text(slide, "AI云端生成 1728×2304\n真实光影、动态姿势、丰富细节 ✓",
         Inches(9.1), Inches(4.1), Inches(3.3), Inches(1.0), size=12, color=GREEN)
add_image_safe(slide, os.path.join(DIR, "flash_hero_v6_small.png"),
               Inches(9.1), Inches(5.2), Inches(3.2), Inches(1.8))

# ================================================================
# Slide 4: 技术方案
# ================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_bg(slide)
add_text(slide, "技术方案", Inches(0.8), Inches(0.3), Inches(6), Inches(0.7),
         size=36, bold=True, color=GOLD)
add_shape(slide, Inches(0.8), Inches(0.9), Inches(2), Inches(0.04), GOLD)

# 流程图 - 从左到右
steps = [
    ("Python脚本", "hidream_gen.py"),
    ("HTTP API", "HF Space Gradio"),
    ("HiDream-O1", "云端生成"),
    ("下载保存", "本地PNG"),
    ("后处理", "校色/裁剪"),
]

for i, (title, desc) in enumerate(steps):
    x = Inches(0.5) + Inches(2.5) * i
    add_shape(slide, x, Inches(1.5), Inches(2.2), Inches(1.2), BG_CARD)
    add_text(slide, title, x + Inches(0.1), Inches(1.55), Inches(2.0), Inches(0.4),
             size=14, bold=True, color=BLUE, align=PP_ALIGN.CENTER)
    add_text(slide, desc, x + Inches(0.1), Inches(1.9), Inches(2.0), Inches(0.5),
             size=11, color=GRAY, align=PP_ALIGN.CENTER)
    if i < len(steps) - 1:
        add_text(slide, "→", x + Inches(2.2), Inches(1.7), Inches(0.4), Inches(0.4),
                 size=24, bold=True, color=GOLD, align=PP_ALIGN.CENTER)

# 工具列表
add_text(slide, "工具链", Inches(0.8), Inches(3.2), Inches(4), Inches(0.5),
         size=20, bold=True, color=WHITE)

tools = [
    "hidream_gen.py  — HiDream-O1 API调用+下载",
    "story_video.py  — 多场景故事视频合成",
    "animate_color.py  — 静态图→呼吸动画+粒子",
    "recolor.py  — 亮度映射配色替换",
    "hidream-mcp.py  — MCP协议工具服务",
    "analyze_viz.py  — 图片指标分析",
]
add_bullet_text(slide, tools, Inches(0.8), Inches(3.8), Inches(6), Inches(3.5),
                size=14, color=GRAY)

# MCP 架构
add_text(slide, "MCP 服务架构", Inches(8), Inches(3.2), Inches(4.5), Inches(0.5),
         size=20, bold=True, color=WHITE)

add_shape(slide, Inches(8), Inches(3.8), Inches(4.5), Inches(3.2), BG_CARD)
mcp_items = [
    "D:\\claudemcp\\.mcp.json",
    "",
    "├─ hidream-mcp.py  ← 闪光奇侠",
    "│   ├── generate_image()",
    "│   └── generate_flash_hero()",
    "│       ├── stand / fly",
    "│       ├── power / attack",
    "│       └── victory / custom",
    "│",
    "├─ free-image-gen-mcp.py",
    "├─ mermaid (diagrams)",
    "└─ playwright (browser)",
]
add_bullet_text(slide, mcp_items, Inches(8.2), Inches(3.9), Inches(4.0), Inches(3.0),
                size=11, color=GRAY)

# ================================================================
# Slide 5: 成果展示
# ================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_bg(slide)
add_text(slide, "最终成果", Inches(0.8), Inches(0.3), Inches(6), Inches(0.7),
         size=36, bold=True, color=GOLD)
add_shape(slide, Inches(0.8), Inches(0.9), Inches(2), Inches(0.04), GOLD)

# v6大图
add_image_safe(slide, os.path.join(DIR, "flash_hero_v6_small.png"),
               Inches(0.8), Inches(1.3), Inches(4.5), Inches(5.8))

# 指标
add_text(slide, "v6 核心指标", Inches(6), Inches(1.3), Inches(6), Inches(0.5),
         size=20, bold=True, color=WHITE)

# 对比表格
metrics = [
    ("指标", "目标", "v4", "v5", "v6"),
    ("R-G相关系数", "0.83", "0.835 ✓", "0.994 ✗", "0.948 ○"),
    ("饱和度", "143", "142 ✓", "153 ✗", "141 ✓"),
    ("亮度", "65", "66 ✓", "41 ✗", "63 ✓"),
    ("清晰度", "161", "146 ✓", "651 ✗", "260 ○"),
    ("分辨率", "-", "474×720", "474×720", "1728×2304 ✓"),
    ("色彩丰富度", "-", "27", "25", "51 ✓"),
]

# 简易表格文字
y = Inches(2.0)
for row_idx, row in enumerate(metrics):
    for col_idx, cell in enumerate(row):
        x = Inches(5.8) + Inches(1.4) * col_idx
        if row_idx == 0:
            c = GOLD
            bold = True
            sz = 13
        else:
            c = WHITE if col_idx == 0 else GRAY
            bold = False
            sz = 12
            if "✓" in cell: c = GREEN
            elif "✗" in cell: c = RED_
            elif "○" in cell: c = GOLD
        add_text(slide, cell, x, y + Inches(0.4) * row_idx, Inches(1.4), Inches(0.4),
                 size=sz, bold=bold, color=c, align=PP_ALIGN.CENTER)

# 总结
add_shape(slide, Inches(5.8), Inches(5.2), Inches(6.8), Inches(1.8), BG_CARD)
summary_items = [
    "✓ 成功通过HiDream-O1云端API生成高质量角色图",
    "✓ v6在饱和度/亮度上几乎完美匹配参考值",
    "✓ 搭建了MCP工具服务，支持一键生成",
    "✓ 支持5种预设场景 + 自定义提示词",
    "△ AI生成的R-G相关系数偏高(0.948 vs 0.83目标)",
]
add_bullet_text(slide, summary_items, Inches(6.0), Inches(5.3), Inches(6.3), Inches(1.6),
                size=13, color=WHITE)

# ================================================================
# Slide 6: 致谢
# ================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_bg(slide)
add_text(slide, "谢谢", Inches(3.5), Inches(2.0), Inches(6), Inches(1.5),
         size=72, bold=True, color=GOLD, align=PP_ALIGN.CENTER)
add_text(slide, "闪光奇侠 · Flash Hero", Inches(3.5), Inches(3.3), Inches(6), Inches(0.8),
         size=24, color=GRAY, align=PP_ALIGN.CENTER)
add_shape(slide, Inches(5.5), Inches(4.2), Inches(2.5), Inches(0.04), GOLD)
add_text(slide, "HiDream-O1 · OpenCV · Python MCP", Inches(3.5), Inches(4.5), Inches(6), Inches(0.5),
         size=16, color=BLUE, align=PP_ALIGN.CENTER)

# 保存
out_path = os.path.join(DIR, "闪光奇侠项目总结.pptx")
prs.save(out_path)
print(f"PPT已保存: {out_path}")
print(f"共 {len(prs.slides)} 页")
