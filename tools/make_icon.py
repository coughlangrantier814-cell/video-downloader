# -*- coding: utf-8 -*-
"""生成应用图标 assets/app.ico。"""
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "app.ico"
SIZE = 256


def rounded_rect_mask(size, radius):
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size - 1, size - 1), radius=radius, fill=255)
    return mask


def make_icon():
    # 竖向渐变
    grad = Image.new("RGB", (1, SIZE))
    top, bottom = (64, 130, 255), (24, 74, 214)
    for y in range(SIZE):
        t = y / (SIZE - 1)
        grad.putpixel((0, y), tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)))
    base = grad.resize((SIZE, SIZE))
    icon = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    icon.paste(base, (0, 0), rounded_rect_mask(SIZE, 58))

    draw = ImageDraw.Draw(icon)
    # 下载箭头
    cx = SIZE // 2
    draw.rounded_rectangle((cx - 17, 54, cx + 17, 138), radius=16, fill="white")
    draw.polygon([(cx - 60, 124), (cx + 60, 124), (cx, 190)], fill="white")
    # 底部托盘
    draw.rounded_rectangle((58, 202, 198, 220), radius=9, fill="white")

    # 轻微高光
    shine = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    ImageDraw.Draw(shine).rounded_rectangle((0, 0, SIZE - 1, 118), radius=58,
                                            fill=(255, 255, 255, 26))
    icon = Image.alpha_composite(icon, shine)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    icon.save(OUT, sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64),
                          (128, 128), (256, 256)])
    print("written:", OUT)


if __name__ == "__main__":
    make_icon()
