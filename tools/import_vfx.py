# tools/import_vfx.py —— 技能特效素材入库
#
# 用法：
#   python tools/import_vfx.py "D:/DownLoad/雪之下雪乃/技能特效"
#   python tools/import_vfx.py "<素材目录>" --size 1024 --check
#
# 做三件事：
#   1. 去背景毛边：原图是 2048² 的白底抠图，边缘有一圈 alpha 很低的白噪点。
#      先按 alpha 曲线压掉低透明度噪点，再过一次 3×3 中值去掉孤立碎点；
#   2. 预乘 alpha 缩放：直接缩 RGBA 会把透明区的白/黑混进边缘形成灰边，
#      这里先乘 alpha 再 LANCZOS，缩完还原；
#   3. 裁到主体外框、居中放进正方形画布，统一成 1024×1024（高光图 1600×900）。
#
# 只处理素材，不改数据。哪张图对应哪个技能写在 game/data/vfx.json 里。

from __future__ import print_function

import io
import os
import sys

try:
    from PIL import Image, ImageChops, ImageFilter
except ImportError:
    print("需要 Pillow：pip install pillow")
    sys.exit(1)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEST = os.path.join(ROOT, "game", "images", "vfx")

# 源文件名 -> 目标文件名（ASCII，打包时不会有中文路径问题）
MAP = [
    ("特效_冷语破防.png", "vfx_frost_critique.png", "square"),
    ("特效_静雪连斩.png", "vfx_silent_blade.png", "square"),
    ("特效_零度裁决 · 绝霜雪葬.png", "vfx_absolute_zero.png", "square"),
    ("奥义特写.jpeg", "vfx_ult_cutin.jpg", "wide"),
]


def clean_alpha(im, floor=40):
    """压掉低透明度毛边 + 去掉孤立碎点（返回新的 RGBA）"""
    r, g, b, a = im.split()

    def curve(v):
        if v < floor:
            return 0
        if v < floor * 2:
            return int(round((v - floor) * 255.0 / float(floor)))
        return v

    a = a.point([curve(v) for v in range(256)])
    a = a.filter(ImageFilter.MedianFilter(3))
    return Image.merge("RGBA", (r, g, b, a))


def premul_resize(im, size):
    """预乘 alpha 后缩放，避免透明区颜色渗进边缘；缩完再还原"""
    r, g, b, a = im.split()
    pr, pg, pb = (ImageChops.multiply(ch, a) for ch in (r, g, b))
    pm = Image.merge("RGBA", (pr, pg, pb, a)).resize(size, Image.LANCZOS)

    # PIL 没有「按另一个通道逐像素查表」的接口，这里直接回填（1024² 量级够快）
    fixed = []
    for px in pm.getdata():
        al = px[3]
        if al == 0:
            fixed.append((0, 0, 0, 0))
        else:
            fixed.append((min(255, px[0] * 255 // al),
                          min(255, px[1] * 255 // al),
                          min(255, px[2] * 255 // al), al))
    res = Image.new("RGBA", pm.size)
    res.putdata(fixed)
    return res


def square_crop(im, size):
    """裁到主体外框 → 居中放进正方形画布（留 6% 边距）"""
    bb = im.split()[3].getbbox()
    if bb:
        im = im.crop(bb)
    side = max(im.size)
    pad = int(round(side * 0.06))
    canvas = Image.new("RGBA", (side + pad * 2, side + pad * 2), (0, 0, 0, 0))
    canvas.paste(im, (pad + (side - im.size[0]) // 2, pad + (side - im.size[1]) // 2), im)
    return premul_resize(canvas, (size, size))


def wide_cover(im, size):
    """16:9 特写：等比填满后居中裁切"""
    tw, th = size
    w, h = im.size
    scale = max(tw / float(w), th / float(h))
    nw, nh = max(1, int(round(w * scale))), max(1, int(round(h * scale)))
    im = im.resize((nw, nh), Image.LANCZOS)
    left, top = (nw - tw) // 2, (nh - th) // 2
    return im.crop((left, top, left + tw, top + th))


def main():
    args = [a for a in sys.argv[1:]]
    check = "--check" in args
    size = 1024
    if "--size" in args:
        size = int(args[args.index("--size") + 1])
    src_dir = next((a for a in args if not a.startswith("--") and not a.isdigit()), "")

    if not check and not os.path.isdir(src_dir):
        print("用法：python tools/import_vfx.py \"<特效素材目录>\" [--size 1024] [--check]")
        return 1

    if not os.path.isdir(DEST):
        os.makedirs(DEST)

    for src_name, dst_name, kind in MAP:
        src = os.path.join(src_dir, src_name)
        dst = os.path.join(DEST, dst_name)
        if check:
            ok = os.path.isfile(dst)
            print("%-28s %s%s" % (dst_name, "OK" if ok else "缺失",
                                  ("  %dx%d" % Image.open(dst).size) if ok else ""))
            continue
        if not os.path.isfile(src):
            print("跳过（源文件不存在）：%s" % src)
            continue
        im = Image.open(src)
        if kind == "square":
            im = clean_alpha(im.convert("RGBA"))
            out = square_crop(im, size)
        else:
            out = wide_cover(im.convert("RGB"), (1600, 900))
        out.save(dst, quality=92) if dst.lower().endswith(".jpg") else out.save(dst)
        kb = os.path.getsize(dst) / 1024.0
        print("%-28s %s  %.0f KB" % (dst_name, out.size, kb))
    print("特效素材目录：%s" % DEST)
    return 0


if __name__ == "__main__":
    sys.exit(main())
