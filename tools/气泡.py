#!/usr/bin/env python3
# 生成一段「气泡上升」的黑底素材，叠到画面上用 blend=screen 即可
# 用法: python3 工具/气泡.py 输出.mp4 [秒数]
import sys, random, subprocess, os, tempfile
from PIL import Image, ImageDraw

out = sys.argv[1] if len(sys.argv) > 1 else "MV/assets/bubbles.mp4"
secs = float(sys.argv[2]) if len(sys.argv) > 2 else 3.0
W, H, FPS = 720, 1280, 30
n = int(secs * FPS)
random.seed(7)

# 每颗气泡：初始位置、半径、速度、透明度
bubbles = []
for _ in range(40):
    bubbles.append({
        "x": random.uniform(0, W), "y": random.uniform(0, H * 1.6),
        "r": random.uniform(1.5, 5.5), "v": random.uniform(1.2, 3.2),
        "a": random.uniform(90, 200),
    })

tmp = tempfile.mkdtemp()
for i in range(n):
    img = Image.new("L", (W, H), 0)   # 灰度图，白色=亮
    d = ImageDraw.Draw(img)
    for b in bubbles:
        y = (b["y"] - b["v"] * i) % (H * 1.6)
        a = int(b["a"] * (0.4 + 0.6 * (y / H)))  # 越高越淡
        r = b["r"]
        d.ellipse([b["x"] - r, y - r, b["x"] + r, y + r], fill=min(a, 255))
    img.save(f"{tmp}/f{i:04d}.png")

subprocess.run(["ffmpeg", "-y", "-framerate", str(FPS), "-i", f"{tmp}/f%04d.png",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", out],
               check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print(f"OK {out} ({n} 帧, {secs}s)")
