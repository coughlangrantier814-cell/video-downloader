# -*- coding: utf-8 -*-
"""生成 GitHub 社交预览图 assets/social-preview.png (1280x640)。"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
W, H = 1280, 640

FONT_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"
FONT_REG = r"C:\Windows\Fonts\msyh.ttc"


def font(path, size):
    return ImageFont.truetype(path, size)


def gradient(w, h, top, bottom):
    img = Image.new("RGB", (1, h))
    for y in range(h):
        t = y / max(1, h - 1)
        img.putpixel((0, y), tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)))
    return img.resize((w, h))


def rounded_image(img, radius):
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, img.size[0] - 1, img.size[1] - 1),
                                           radius=radius, fill=255)
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    out.paste(img.convert("RGBA"), (0, 0), mask)
    return out


def main():
    base = gradient(W, H, (10, 16, 32), (18, 36, 72)).convert("RGBA")

    # 装饰光斑
    deco = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(deco)
    d.ellipse((-180, -220, 420, 380), fill=(47, 107, 255, 28))
    d.ellipse((850, 380, 1420, 950), fill=(79, 140, 255, 22))
    d.ellipse((520, -260, 900, 120), fill=(217, 79, 138, 18))
    base = Image.alpha_composite(base, deco)

    draw = ImageDraw.Draw(base)
    # 左上角 badge
    draw.rounded_rectangle((72, 92, 286, 140), radius=24, fill=(47, 107, 255, 70),
                           outline=(120, 170, 255, 180), width=2)
    draw.text((90, 101), "开源 · Windows 免安装", font=font(FONT_BOLD, 22), fill=(226, 236, 255, 255))

    # 标题
    draw.text((72, 172), "视频下载器", font=font(FONT_BOLD, 96), fill=(255, 255, 255, 255))
    draw.text((76, 292), "粘贴链接 · 选画质 · 一键下载", font=font(FONT_REG, 31),
              fill=(203, 213, 225, 255))

    # 卖点
    y = 372
    draw.text((76, y), "免安装 · 内置 ffmpeg · 1000+ 网站", font=font(FONT_BOLD, 27),
              fill=(147, 197, 253, 255))
    draw.text((76, y + 46), "批量下载 · 4K / 1080p / MP3 · 抖音免登录", font=font(FONT_REG, 25),
              fill=(203, 213, 225, 255))

    # 主题色点
    colors = ["#2f6bff", "#4f8cff", "#0e7ab8", "#1f8a5b", "#d94f8a", "#e07a2e"]
    cx, cy = 86, 500
    for i, color in enumerate(colors):
        x = cx + i * 44
        draw.ellipse((x, cy, x + 30, cy + 30), fill=color, outline=(255, 255, 255, 90), width=2)
    draw.text((cx + 6 * 44 + 10, cy + 1), "6 套主题 + 自定义配色", font=font(FONT_REG, 22),
              fill=(203, 213, 225, 255))

    # 底部仓库地址
    draw.text((76, 574), "github.com/coughlangrantier814-cell/video-downloader",
              font=font(FONT_REG, 20), fill=(148, 163, 184, 255))

    # 右侧界面截图
    shot = Image.open(ASSETS / "screenshot.png").convert("RGB")
    # 去掉标题栏和底部空白，只保留内容
    shot = shot.crop((0, 30, shot.width, shot.height - 6))
    target_w = 560
    target_h = int(shot.height * target_w / shot.width)
    shot = shot.resize((target_w, target_h), Image.LANCZOS)
    card = rounded_image(shot, 18)

    # 阴影
    pad = 36
    shadow = Image.new("RGBA", (card.width + pad * 2, card.height + pad * 2), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle((pad, pad + 10, pad + card.width, pad + 10 + card.height),
                                             radius=20, fill=(0, 0, 0, 150))
    shadow = shadow.filter(ImageFilter.GaussianBlur(18))
    sx = W - target_w - 54
    sy = (H - card.height) // 2 - 6
    base = Image.alpha_composite(base, shadow) if False else base
    # 用 alpha_composite 合成阴影和卡片
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    layer.alpha_composite(shadow, (sx - pad, sy - pad + 4))
    layer.alpha_composite(card, (sx, sy))
    ImageDraw.Draw(layer).rounded_rectangle((sx, sy, sx + target_w, sy + target_h),
                                            radius=18, outline=(120, 150, 220, 90), width=2)
    base = Image.alpha_composite(base, layer)

    out = ASSETS / "social-preview.png"
    base.convert("RGB").save(out, quality=95)
    print("saved:", out, base.size)


if __name__ == "__main__":
    main()
