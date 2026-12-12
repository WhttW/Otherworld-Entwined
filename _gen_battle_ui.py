# -*- coding: utf-8 -*-
"""生成战斗界面所需素材（一次性脚本，跑完可删）"""
import os
from PIL import Image, ImageDraw, ImageFilter

IMG = "game/images"
PANEL = os.path.join(IMG, "ui", "panels")

# ---------- 1. 头像裁切（1080x1440 立绘 -> 220x264 胸像） ----------
for src, dst in [("char_player_normal", "face_player"), ("char_elin_normal", "face_elin")]:
    im = Image.open(os.path.join(IMG, "char", src + ".png")).convert("RGBA")
    bust = im.crop((300, 60, 800, 660)).resize((220, 264), Image.LANCZOS)
    bust.save(os.path.join(IMG, "char", dst + ".png"))
    print("face:", dst, bust.size)

# ---------- 2. 细金色边框（9 宫格，用于战斗小面板 / 卡片） ----------
S = 96
thin = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(thin)
d.rounded_rectangle([0, 0, S - 1, S - 1], radius=12, fill=(18, 12, 8, 225),
                    outline=(0, 0, 0, 210), width=2)
d.rounded_rectangle([3, 3, S - 4, S - 4], radius=10, outline=(176, 138, 78, 255), width=2)
d.rounded_rectangle([6, 6, S - 7, S - 7], radius=8, outline=(92, 66, 34, 220), width=1)
# 顶部一道高光，增加金属感
d.line([(14, 4), (S - 15, 4)], fill=(236, 200, 130, 120), width=1)
thin.save(os.path.join(PANEL, "frame_thin.png"))
print("frame_thin ok")

# ---------- 3. 指令按钮（常态 / 悬停） ----------
def cmd_slot(path, fill, border, inner, glow=None):
    S = 140
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if glow:
        # 外层柔光
        g = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        dg = ImageDraw.Draw(g)
        dg.rounded_rectangle([2, 2, S - 3, S - 3], radius=14, outline=glow, width=6)
        g = g.filter(ImageFilter.GaussianBlur(3))
        im.alpha_composite(g)
    d.rounded_rectangle([4, 4, S - 5, S - 5], radius=12, fill=fill,
                        outline=border, width=2)
    d.rounded_rectangle([9, 9, S - 10, S - 10], radius=8, outline=inner, width=1)
    im.save(path)
    print("slot:", os.path.basename(path), im.size)

cmd_slot(os.path.join(PANEL, "cmd_slot.png"),
         fill=(26, 18, 12, 235), border=(126, 96, 52, 255), inner=(60, 44, 26, 220))
cmd_slot(os.path.join(PANEL, "cmd_slot_hover.png"),
         fill=(64, 46, 24, 240), border=(240, 200, 116, 255), inner=(255, 228, 163, 200),
         glow=(255, 214, 140, 110))

# ---------- 4. 队伍卡片底板（可比 frame_thin 更暗一点） ----------
card = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(card)
d.rounded_rectangle([0, 0, S - 1, S - 1], radius=12, fill=(14, 10, 7, 220),
                    outline=(0, 0, 0, 200), width=2)
d.rounded_rectangle([3, 3, S - 4, S - 4], radius=10, outline=(150, 116, 64, 235), width=2)
card.save(os.path.join(PANEL, "card_dark.png"))
print("card_dark ok")
