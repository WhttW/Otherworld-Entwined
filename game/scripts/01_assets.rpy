# 01_assets.rpy —— 占位资源与角色定义
#
# 素材策略（重要）：所有图像都走 art_bg / art_sprite——
#   文件存在就用真实素材，不存在就用「带文字标注的色块」占位
#   （标明这是什么场景、多大、该叫什么文件名），方便对着占位图找素材。
# 素材可以一张一张往 game/images/ 里丢，丢一张生效一张。
# 规格与命名见 docs/素材清单.md

init -10 python:

    def ph_box(size, color, title, note, title_size, note_size,
               tpos=(0.5, 0.45), npos=(0.5, 0.56)):
        """色块占位：纯色底 + 标题与规格说明（tpos/npos 可调位置，避开界面元素）。"""
        return Fixed(
            Solid(color),
            Text(title, size=title_size, color="#ffffff", text_align=0.5,
                 xalign=tpos[0], yalign=tpos[1]),
            Text(note, size=note_size, color="#ffffffb0", text_align=0.5,
                 xalign=npos[0], yalign=npos[1]),
            xysize=size,
        )

    def art_bg(path, color, title, note, tpos=(0.5, 0.45), npos=(0.5, 0.56)):
        """背景／整图：有图用图，没图用带标注的色块。"""
        if renpy.loadable(path):
            return path
        return ph_box((1920, 1080), color, title, note, 58, 30, tpos, npos)

    def art_sprite(path, color, title, note, size=(380, 640)):
        """立绘：有图用图，没图用带标注的色块卡片。"""
        if renpy.loadable(path):
            return path
        return ph_box(size, color, title, note, 26, 18)


init:
    # ---- 基础色 ----
    image black = Solid("#000000")

    # ---- 村庄地点背景：1920x1080，放 game/images/bg/bg_xxx.png ----
    image bg_home = art_bg("images/bg/bg_home.png", "#2b2119",
                           "场景背景 A：家", "1920 × 1080　bg_home.png")
    image bg_square = art_bg("images/bg/bg_square.png", "#232833",
                             "场景背景 B：村中心广场", "1920 × 1080　bg_square.png")
    image bg_shop = art_bg("images/bg/bg_shop.png", "#2e2418",
                           "场景背景 C：杂货铺", "1920 × 1080　bg_shop.png")
    image bg_gate = art_bg("images/bg/bg_gate.png", "#1e2721",
                           "场景背景 D：村口", "1920 × 1080　bg_gate.png")

    # ---- 村庄外 ----
    image bg_forest = art_bg("images/bg/bg_forest.png", "#14201a",
                             "场景背景 E：森林外围", "1920 × 1080　bg_forest.png")
    # 战斗背景的标注挪到左下空白处，避免被居中的敌人立绘挡住
    image bg_battle = art_bg("images/bg/bg_battle.png", "#10131c",
                             "战斗背景 F：通用战场", "1920 × 1080　bg_battle.png",
                             tpos=(0.05, 0.60), npos=(0.05, 0.66))

    # ---- 角色立绘：1080x1440 透明 PNG，放 game/images/char/ ----
    image char_player = art_sprite("images/char/char_player_normal.png", "#3f7fd6",
                                   "立绘：主角", "1080×1440 透明")
    image char_elin = art_sprite("images/char/char_elin_normal.png", "#7b56c9",
                                 "立绘：艾琳（普通）", "1080×1440 透明")
    image char_elin_smile = art_sprite("images/char/char_elin_smile.png", "#7b56c9",
                                       "立绘：艾琳（微笑）", "1080×1440 透明")
    image char_elin_angry = art_sprite("images/char/char_elin_angry.png", "#7b56c9",
                                       "立绘：艾琳（生气）", "1080×1440 透明")

    # ---- 小怪 ----
    image char_slime = art_sprite("images/char/char_slime.png", "#3f8f5a",
                                  "立绘：腐化史莱姆", "900×900 透明")
    image char_wolf = art_sprite("images/char/char_wolf.png", "#8a6a3a",
                                 "立绘：荒野狼", "900×900 透明")


# ---- 对话角色 ----
define mc = Character("主角", color="#7fc4ff")
define elin = Character("艾琳", color="#c9a4ff")
define shopkeeper = Character("杂货铺老板", color="#e8c48a")
