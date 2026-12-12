# tools/gen_bag_ui.py —— 生成「行囊」界面用的扁平化素材
#
# 参考 D:/DownLoad/code_artifact (2).html 的 CSS：
#   .wood-panel  = 1px #b89352 边框 + inset 0 0 0 3px #140e0a + inset 0 0 0 4px rgba(138,109,59,.55) + 6px 圆角
#   .inset-box   = 1px rgba(138,109,59,.45) 边框 + #1a130e 底 + 4px 圆角
#   .item-row    = rgba(26,19,14,.72) 底 + 上下右 1px rgba(138,109,59,.18) + 左侧 3px 品级色带
#   .gold-btn    = #2d2118→#201711 渐变 + 1px #8a6d3b；.primary = #7d6131→#56411f + 1px #d8b779
#   body         = #1a130e→#140e0a 渐变 + 顶部暖金光晕 + 细木纹
#
# Ren'Py 没有 CSS，所以把上面这些规则烤成九宫格 PNG，界面里用 Frame 拉伸。
# 运行：python tools/gen_bag_ui.py

import os
from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "game", "images", "ui", "bag")
SS = 4  # 超采样倍数，缩回去就是抗锯齿


def hexc(s, a=255):
    s = s.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), a)


def save(img, name, size=None):
    if size:
        img = img.resize(size, Image.LANCZOS)
    img.save(os.path.join(OUT, name))
    print("  ->", name, img.size)


def rounded(w, h, radius, fill=None, outline=None, width=1, corners=(True, True, True, True)):
    """超采样画圆角矩形"""
    big = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    d.rounded_rectangle([0, 0, w * SS - 1, h * SS - 1], radius=radius * SS,
                        fill=fill, outline=outline, width=max(1, width * SS),
                        corners=corners)
    return big


def vgrad(w, h, c1, c2):
    strip = Image.new("RGBA", (1, h))
    for y in range(h):
        t = y / max(1, h - 1)
        strip.putpixel((0, y), tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(4)))
    return strip.resize((w, h), Image.BILINEAR)


def main():
    os.makedirs(OUT, exist_ok=True)

    # ---------- 1. 整屏背景：深木渐变 + 顶部暖金光晕 + 细木纹 ----------
    w, h = 1920, 1080
    bg = vgrad(w, h, hexc("1a130e"), hexc("140e0a"))

    glow = Image.new("L", (240, 200), 0)
    gd = ImageDraw.Draw(glow)
    for y in range(200):
        for x in range(240):
            dx = (x - 120) / 120.0
            dy = (y - 0) / 200.0
            d = (dx * dx + dy * dy) ** 0.5
            v = max(0.0, 1.0 - d)
            gd.point((x, y), int(v * v * 255))
    glow = glow.resize((w, int(h * 0.62)), Image.BILINEAR)
    tint = Image.new("RGBA", glow.size, hexc("b89352", 18))
    tint.putalpha(glow.point(lambda p: int(p * 18 / 255)))
    bg.alpha_composite(tint, (0, 0))

    tex = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    td = ImageDraw.Draw(tex)
    for x in range(0, w, 18):          # 竖纹：rgba(255,255,255,.012)
        td.rectangle([x, 0, x + 1, h], fill=(255, 255, 255, 3))
    for y in range(0, h, 12):          # 横纹：rgba(0,0,0,.08)
        td.rectangle([0, y, w, y], fill=(0, 0, 0, 20))
    bg.alpha_composite(tex)
    save(bg, "bg_wood.png")

    # ---------- 2. 面板：只有边框的一层（中心透明，底下铺 panel_fill） ----------
    S = 48
    img = Image.new("RGBA", (S * SS, S * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # 外框 1px #b89352
    d.rounded_rectangle([0, 0, S * SS - 1, S * SS - 1], radius=6 * SS,
                        outline=hexc("b89352"), width=SS)
    # 内圈 3px #140e0a
    d.rounded_rectangle([SS, SS, (S - 1) * SS - 1, (S - 1) * SS - 1], radius=5 * SS,
                        outline=hexc("140e0a"), width=3 * SS)
    # 再内圈 1px rgba(138,109,59,.55)
    d.rounded_rectangle([4 * SS, 4 * SS, (S - 4) * SS - 1, (S - 4) * SS - 1], radius=4 * SS,
                        outline=hexc("8a6d3b", 140), width=SS)
    save(img, "panel.png", (S, S))

    # 面板底色：170deg 深木渐变 + 10px 一道的浅纹
    fill = vgrad(8, 1080, hexc("241a13"), hexc("1a130e"))
    fd = ImageDraw.Draw(fill)
    for y in range(0, 1080, 10):
        fd.rectangle([0, y, 7, y], fill=(255, 255, 255, 3))
    save(fill, "panel_fill.png")

    # ---------- 3. inset-box ----------
    S = 24
    img = rounded(S, S, 4, fill=hexc("1a130e"), outline=hexc("8a6d3b", 115), width=1)
    save(img, "inset.png", (S, S))

    # ---------- 4. 物品行：常态 / 悬停 / 选中 ----------
    S = 24
    row = rounded(S, S, 4, fill=hexc("1a130e", 184), outline=hexc("8a6d3b", 46),
                  width=1, corners=(False, True, True, False))
    save(row, "row.png", (S, S))

    row_h = rounded(S, S, 4, fill=hexc("2d2118", 199), outline=hexc("b89352", 115),
                    width=1, corners=(False, True, True, False))
    save(row_h, "row_hover.png", (S, S))

    row_s = rounded(S, S, 4, fill=hexc("2d2118", 238), outline=hexc("b89352"),
                    width=1, corners=(False, True, True, False))
    save(row_s, "row_sel.png", (S, S))

    # ---------- 5. 按钮：金色主按钮 / 深木次按钮（各带 hover） ----------
    S = 28
    def btn(name, c1, c2, border):
        b = Image.new("RGBA", (S * SS, S * SS), (0, 0, 0, 0))
        grad = vgrad(S * SS, S * SS, hexc(c1), hexc(c2))
        mask = Image.new("L", (S * SS, S * SS), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, S * SS - 1, S * SS - 1],
                                               radius=3 * SS, fill=255)
        b.paste(grad, (0, 0), mask)
        ImageDraw.Draw(b).rounded_rectangle([SS // 2, SS // 2, S * SS - 1 - SS // 2, S * SS - 1 - SS // 2],
                                            radius=3 * SS, outline=hexc(border), width=SS)
        save(b, name, (S, S))

    btn("btn_gold.png", "7d6131", "56411f", "d8b779")
    btn("btn_gold_hover.png", "91713b", "684f26", "efe4cf")
    btn("btn_dark.png", "2d2118", "201711", "8a6d3b")
    btn("btn_dark_hover.png", "3a2b20", "281d15", "b89352")

    # ---------- 6. 输入框 / 排序小按钮 ----------
    S = 22
    save(rounded(S, S, 4, fill=hexc("1a130e"), outline=hexc("8a6d3b", 166), width=1),
         "field.png", (S, S))
    save(rounded(S, S, 4, fill=hexc("2d2118"), outline=hexc("d8b779"), width=1),
         "field_on.png", (S, S))

    # ---------- 7. 底部提示条 ----------
    S = 22
    save(rounded(S, S, 4, fill=hexc("140e0a", 250), outline=hexc("b89352"), width=1),
         "toast.png", (S, S))

    # ---------- 8. 分类页选中态：只有一条 2px 金色下划线 ----------
    tab = Image.new("RGBA", (12, 12), (0, 0, 0, 0))
    ImageDraw.Draw(tab).rectangle([0, 10, 11, 11], fill=hexc("b89352"))
    save(tab, "tab_on.png")

    print("done:", OUT)


if __name__ == "__main__":
    main()
