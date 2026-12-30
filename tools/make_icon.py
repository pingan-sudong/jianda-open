# -*- coding: utf-8 -*-
"""纯色检察藏蓝底 + 两行「检答 / 精选」白色粗体，安全区内嵌，同步 Android 图标。"""
import os, math
from PIL import Image, ImageDraw, ImageFont

BG = "#0B2F63"
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
S = 1024                      # 高分辨率母版
FS = 184                      # 1024 画布字号（= 512 画布 92）
TRACK = 32                    # 同行两字字距（= 512 画布 16）
GAP = 66                      # 两行行距（= 512 画布 33）
RES = os.path.join("/workspace", "检答网APP")
RES_DIR = os.path.join(RES, "apk_src/android/app/src/main/res")
font = ImageFont.truetype(FONT, FS, index=2)


def draw_text(draw, text, cx, cy, fill):
    boxes = [draw.textbbox((0, 0), ch, font=font) for ch in text]
    widths = [b[2] - b[0] for b in boxes]
    total = sum(widths) + TRACK * (len(text) - 1)
    top = min(b[1] for b in boxes)
    bottom = max(b[3] for b in boxes)
    h = bottom - top
    x = cx - total / 2
    y = cy - h / 2 - top
    for ch, w in zip(text, widths):
        draw.text((x, y), ch, font=font, fill=fill)
        x += w + TRACK
    return (cx - total / 2, cy - h / 2, cx + total / 2, cy + h / 2)


def make(bg):
    im = Image.new("RGBA", (S, S), bg)
    d = ImageDraw.Draw(im)
    b1 = draw_text(d, "检答", S / 2, S / 2 - (FS + GAP) / 2, (255, 255, 255, 255))
    b2 = draw_text(d, "精选", S / 2, S / 2 + (FS + GAP) / 2, (255, 255, 255, 255))
    return im, (b1, b2)


def save(im, path, size):
    out = im.resize((size, size), Image.LANCZOS)
    out.save(path, "PNG", optimize=True)
    return out


square, boxes = make(BG + "FF")
# 安全区校验：Android 自适应圆形遮罩直径 = 66/108 画布
half_w = max(b[2] - S / 2 for b in boxes)
half_h = max(max(abs(b[1] - S / 2), abs(b[3] - S / 2)) for b in boxes)
corner = math.hypot(half_w, half_h)
limit = S * 66 / 108 / 2
print("文字半宽 %.1f 半高 %.1f 角距 %.1f 安全半径 %.1f -> %s" %
      (half_w, half_h, corner, limit, "安全" if corner < limit else "超标"))
assert corner < limit

# 网页/交付图标
for size in (1024, 512, 192, 180):
    save(square, os.path.join(RES, "icon/icon-%d.png" % size), size)

# Android 传统图标（方/圆）
dens = {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}
for k, sz in dens.items():
    d = os.path.join(RES_DIR, "mipmap-" + k)
    save(square, os.path.join(d, "ic_launcher.png"), sz)
    save(square, os.path.join(d, "ic_launcher_round.png"), sz)

# Android 自适应前景层：透明背景，仅两行白字（108dp 画布对应各密度 108/162/216/324/432）
trans, _ = make((0, 0, 0, 0))
for k, sz in dens.items():
    d = os.path.join(RES_DIR, "mipmap-" + k)
    save(trans, os.path.join(d, "ic_launcher_foreground.png"), round(sz * 108 / 48))
print("图标生成完成")
