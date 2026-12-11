#!/usr/bin/env python3
# 透明标题卡：白字 + 黑色柔影 + 细描边，亮底/暗底都压得住
# 用法: python3 标题卡.py "别忘了呼吸" out.png [字号=96]
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONT = "/system/fonts/NotoSansCJK-Regular.ttc"

def make(text, out, size=96, pad=36):
    font = ImageFont.truetype(FONT, size, index=2)   # index 2 = 黑体 SC
    d0 = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    b = d0.textbbox((0, 0), text, font=font)
    tw, th = b[2] - b[0], b[3] - b[1]
    W, H = tw + pad * 2 + 40, th + pad * 2 + 40
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    # 1) 柔影：同一句黑字，模糊后垫在下面
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.text((pad + 20, pad + 24), text, font=font, fill=(3, 8, 16, 210))
    shadow = shadow.filter(ImageFilter.GaussianBlur(10))
    img.alpha_composite(shadow)
    img.alpha_composite(shadow)          # 叠两遍更实

    # 2) 描边
    od = ImageDraw.Draw(img)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            if dx or dy:
                od.text((pad + 20 + dx, pad + 20 + dy), text, font=font, fill=(6, 14, 26, 200))

    # 3) 字
    ImageDraw.Draw(img).text((pad + 20, pad + 20), text, font=font, fill=(255, 255, 255, 255))
    img.save(out)
    print(f"OK {out} ({W}x{H})")

if __name__ == "__main__":
    a = sys.argv[1:]
    make(a[0], a[1], int(a[2]) if len(a) > 2 else 96)
