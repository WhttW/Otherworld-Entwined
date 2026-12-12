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

    # ---- 角色立绘 ----
    # 角色立绘**不在这个文件里逐个人写**：每个角色目录的 character.rpy 里登记
    # assets.portrait / portrait_friendly / portrait_angry，init 10 会自动注册成
    # image char_<id> / char_<id>_smile / char_<id>_angry（见 characters/_registry.rpy）。
    # 加角色不用改这里，这样也就不会出现「路径写在两个地方、其中一个失效」的情况。

    # ---- 小怪 ----
    image char_slime = art_sprite("images/char/char_slime.png", "#3f8f5a",
                                  "立绘：腐化史莱姆", "900×900 透明")
    image char_wolf = art_sprite("images/char/char_wolf.png", "#8a6a3a",
                                 "立绘：荒野狼", "900×900 透明")


# ---- 对话角色 ----
# 主角是玩家自己，留在这里；其余角色的 Character 定义跟着角色走，
# 见 game/characters/<id>/character.rpy（名字、颜色和角色数据放在一处）。
define mc = Character("主角", color="#7fc4ff")


init 10 python:

    def char_art_audit():
        """立绘自检：角色登记的素材必须在、且符合 CHAR_ART 的唯一标准。

        只报**素材问题**（缺文件 / 画布尺寸不对），不提供「按角色调位置」的补丁：
        不符合标准就重跑 `python tools/asset_frame.py --fix --avatar` 归一化素材。"""
        problems = []
        plan = (("portrait", "portrait"), ("portrait_friendly", "portrait"),
                ("portrait_angry", "portrait"), ("sprite", "portrait"),
                ("avatar", "avatar"))
        for cid in CHAR_ORDER:
            for key, kind in plan:
                fn = ((char_get(cid) or {}).get("assets") or {}).get(key)
                if not fn:
                    continue
                path = char_image(cid, key)
                if not renpy.loadable(path):
                    problems.append("%s 的 %s 素材不存在：%s" % (cid, key, path))
                elif not char_art_ok(path, kind):
                    problems.append("%s 的 %s 画布不是 %dx%d：%s（跑 tools/asset_frame.py --fix）"
                                    % (cid, key, CHAR_ART[kind][0], CHAR_ART[kind][1], path))
            back = char_nb(cid).get("back_sprite")
            if back:
                path = _char_file(cid, back)
                if not renpy.loadable(path):
                    problems.append("%s 的出战立绘不存在：%s" % (cid, path))
                elif not char_art_ok(path, "back"):
                    problems.append("%s 的出战立绘画布不是 %dx%d：%s（跑 tools/asset_frame.py --fix）"
                                    % (cid, CHAR_ART["back"][0], CHAR_ART["back"][1], path))
        return problems

    store.char_art_problems = char_art_audit()
    if store.char_art_problems:
        print("[art] 立绘素材自检发现问题：")
        for _p in store.char_art_problems:
            print("  - " + _p)
