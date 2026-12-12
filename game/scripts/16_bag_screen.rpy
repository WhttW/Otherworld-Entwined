# 16_bag_screen.rpy —— 行囊（背包）界面
#
# 严格照 D:/DownLoad/code_artifact (2).html 的样式做，不使用游戏里原来的雕花木框：
#   · 深木渐变整屏底（#1a130e→#140e0a + 顶部暖金光晕 + 细木纹）
#   · 面板 = 1px #b89352 边框 + 内侧 3px #140e0a 暗圈 + 1px 暗金细圈 + 6px 圆角
#   · 内嵌块 = 1px rgba(138,109,59,.45) + #1a130e 底 + 4px 圆角
#   · 物品行 = 左 3px 品级色带 + 上下右 1px 暗金细线 + 半透明深底；选中转金色边框
#   · 主按钮 = #7d6131→#56411f 渐变 + 1px #d8b779；次按钮 = 深木渐变 + 1px #8a6d3b
#   · 分类页 = 纯文字 + 2px 金色下划线；标题用参考文件里的 Noto Serif SC
# 这些规则在 tools/gen_bag_ui.py 里烤成了九宫格 PNG（game/images/ui/bag/）。
#
# 界面本身不含硬编码道具：分类、条目、数值、效果全部来自 15_bag.rpy 的 bag_filter()。

# ================= 字号与文字样式（对齐 HTML 的排版层级） =================

style bag_h1 is text:
    font "fonts/NotoSerifSC-Bold.ttf"
    size 30
    color "#efe4cf"
    bold True

style bag_name is text:
    font "fonts/NotoSerifSC-Bold.ttf"
    size 30
    bold True

style bag_name_row is text:
    font "fonts/NotoSerifSC-Bold.ttf"
    size 18
    bold True

style bag_body is text:
    size 14
    color "#a89882"

style bag_label is text:
    size 15
    color "#a89882"

style bag_value is text:
    size 15
    color "#efe4cf"

style bag_section is text:
    size 15
    color "#b89352"
    bold True

# 分类页：纯文字，选中只加一条 2px 金色下划线
style bag_tab is button:
    background None
    hover_background None
    padding (2, 8, 2, 10)

style bag_tab_on is bag_tab:
    background Frame("images/ui/bag/tab_on.png", 4, 5, 4, 2)

style bag_tab_text is button_text:
    size 17
    color "#a89882"
    hover_color "#efe4cf"
    bold False

style bag_tab_on_text is bag_tab_text:
    color "#efe4cf"
    bold True

# 排序小按钮（对应 HTML 里的排序下拉框）
style bag_chip is button:
    background Frame("images/ui/bag/field.png", 6, 6)
    hover_background Frame("images/ui/bag/field_on.png", 6, 6)
    padding (14, 6)

style bag_chip_text is button_text:
    size 15
    color "#c9b99e"
    hover_color "#efe4cf"
    xalign 0.5

style bag_chip_on is button:
    background Frame("images/ui/bag/field_on.png", 6, 6)
    hover_background Frame("images/ui/bag/field_on.png", 6, 6)
    padding (14, 6)

style bag_chip_on_text is button_text:
    size 15
    color "#ffe4a3"
    hover_color "#ffe4a3"
    bold True
    xalign 0.5

# 主按钮 / 次按钮
style bag_btn_gold is button:
    background Frame("images/ui/bag/btn_gold.png", 8, 8)
    hover_background Frame("images/ui/bag/btn_gold_hover.png", 8, 8)
    padding (20, 10)

style bag_btn_gold_text is button_text:
    size 16
    color "#fffaf0"
    hover_color "#ffffff"
    bold True
    xalign 0.5
    text_align 0.5

style bag_btn_dark is button:
    background Frame("images/ui/bag/btn_dark.png", 8, 8)
    hover_background Frame("images/ui/bag/btn_dark_hover.png", 8, 8)
    insensitive_background Frame("images/ui/bag/btn_dark.png", 8, 8)
    padding (20, 10)

style bag_btn_dark_text is button_text:
    size 16
    color "#efe4cf"
    hover_color "#ffffff"
    insensitive_color "#6d6355"
    bold True
    xalign 0.5
    text_align 0.5

# 顶栏的纯文字链接（关闭）
style bag_link is button:
    background None
    hover_background None
    padding (0, 2)

style bag_link_text is button_text:
    size 15
    color "#a89882"
    hover_color "#efe4cf"


# 详情里的一行「标签 …… 数值」+ 1px 分隔线
screen bag_kv(label, value, w=660, vcolor="#efe4cf"):
    vbox:
        spacing 0
        fixed:
            xysize (w, 30)
            text label style "bag_label" yalign 0.5
            text value style "bag_value" color vcolor xalign 1.0 yalign 0.5
        add Solid("#8a6d3b2e") xsize w ysize 1


screen bag_screen():
    modal True
    zorder 120

    default cat = "all"
    default sort = "default"
    default pick = None
    default act = None

    $ _rows = bag_filter(cat, bag_query, sort)
    $ _row = bag_entry_get(pick) if pick else None
    $ _inv = bag_count()

    # 右栏：信息区固定高度，操作区固定 268（内容在区内贴底），两者加起来正好 876
    $ _info_h = 876 - 12 - 268

    # ================= 整屏底 =================
    add "images/ui/bag/bg_wood.png"

    # ================= 顶部栏 =================
    add Solid("#140e0af2") xysize (1920, 68)
    add Solid("#b89352b3") xysize (1920, 1) ypos 67

    hbox:
        xpos 60
        ypos 0
        ysize 68
        spacing 14
        text "行囊" style "bag_h1" yalign 0.5
        add Solid("#8a6d3b99") xsize 1 ysize 20 yalign 0.5
        text "落叶村随身物品" style "bag_body" size 15 yalign 0.5

    hbox:
        xanchor 1.0
        xpos 1860
        ypos 0
        ysize 68
        spacing 24
        text "金币" style "bag_body" size 15 yalign 0.5
        text ("%s G" % format(player.gold, ",")):
            style "bag_body" size 18 color "#d8b779" bold True yalign 0.5
            font "fonts/NotoSerifSC-Bold.ttf"
        textbutton "关闭":
            style "bag_link"
            yalign 0.5
            action Return(True)

    # ================= 主体：左列表 + 右检视 =================
    # ---------- 左：物品列表 ----------
    fixed:
        xpos 60
        ypos 88
        xysize (1030, 916)
        add Transform("images/ui/bag/panel_fill.png", xysize=(1030, 916))
        add Frame("images/ui/bag/panel.png", 18, 18) xysize (1030, 916)

        frame:
            background None
            xysize (1030, 916)
            padding (22, 20)

            vbox:
                spacing 12
                xfill True

                # 分类页
                hbox:
                    spacing 26
                    for _cid, _clabel in ITEM_CATEGORIES:
                        textbutton _clabel:
                            style ("bag_tab_on" if cat == _cid else "bag_tab")
                            alt ("分类 " + _clabel)
                            action [SetScreenVariable("cat", _cid),
                                    SetScreenVariable("pick", None),
                                    SetScreenVariable("act", None)]
                        # textbutton 的文案样式必须通过 style 指定，这里用两张 style 切换

                # 搜索 + 排序
                hbox:
                    spacing 10
                    frame:
                        background Frame("images/ui/bag/field.png", 6, 6)
                        xysize (420, 42)
                        padding (14, 8)
                        hbox:
                            spacing 8
                            xfill True
                            text "搜索" style "bag_body" yalign 0.5
                            input:
                                value VariableInputValue("bag_query")
                                length 12
                                size 16
                                color "#efe4cf"
                                yalign 0.5
                    null width 8
                    text "排序" style "bag_body" yalign 0.5
                    for _sid, _slabel in BAG_SORTS:
                        textbutton _slabel:
                            style ("bag_chip_on" if sort == _sid else "bag_chip")
                            yalign 0.5
                            alt ("排序 " + _slabel)
                            action SetScreenVariable("sort", _sid)

                # 物品行
                viewport:
                    xfill True
                    yfill True
                    mousewheel True
                    draggable True

                    vbox:
                        spacing 8
                        xfill True

                        if not _rows:
                            frame:
                                background Frame("images/ui/bag/inset.png", 8, 8)
                                xfill True
                                padding (18, 22)
                                vbox:
                                    spacing 6
                                    text "暂无符合条件的物品" size 16 color "#c9b99e"
                                    text "打怪掉落的素材与装备会自动进来；角色自带的初始配装也一直留在行囊里，换下不会消失。":
                                        style "bag_body"

                        for _item in _rows:
                            $ _sel = (pick == _item["key"])
                            $ _tag = ""
                            $ _tagcol = "#a89882"
                            if _item["worn_by"]:
                                $ _tag = "装备中：" + char_name(_item["worn_by"])
                                $ _tagcol = "#6ee7b7"
                            elif _item["bound"]:
                                $ _tag = "初始配装"
                                $ _tagcol = "#a89882"
                            elif _item["category"] == "quest":
                                $ _tag = "任务"
                                $ _tagcol = "#d8b779"

                            fixed:
                                xsize 986
                                ysize 74
                                button:
                                    xsize 986
                                    ysize 74
                                    background Frame(("images/ui/bag/row_sel.png" if _sel else "images/ui/bag/row.png"), 8, 8)
                                    hover_background Frame(("images/ui/bag/row_sel.png" if _sel else "images/ui/bag/row_hover.png"), 8, 8)
                                    padding (18, 8)
                                    alt ("查看 " + _item["name"])
                                    action [SetScreenVariable("pick", _item["key"]),
                                            SetScreenVariable("act", None)]
                                    fixed:
                                        xfill True
                                        yfill True
                                        vbox:
                                            yalign 0.5
                                            spacing 3
                                            hbox:
                                                spacing 8
                                                text ("[[" + _item["qname"] + "]]"):
                                                    size 14 color _item["qcolor"] bold True
                                                text _item["name"]:
                                                    style "bag_name_row"
                                                    color _item["qcolor"]
                                                if _tag:
                                                    text _tag size 13 color _tagcol yalign 1.0
                                            text _item["summary"]:
                                                size 13 color "#a89882"
                                                xmaximum 760
                                        text ("×%d" % _item["qty"]):
                                            size 16 color "#c9b99e" bold True
                                            xalign 1.0
                                            yalign 0.5
                                # 左边缘 3px 品级色带（盖住行的左边框，对应 CSS border-left）
                                add Solid(_item["qcolor"]) xsize 3 ysize 74

    # ---------- 右：检视与操作 ----------
    fixed:
        xpos 1112
        ypos 88
        xysize (748, 916)
        add Transform("images/ui/bag/panel_fill.png", xysize=(748, 916))
        add Frame("images/ui/bag/panel.png", 18, 18) xysize (748, 916)

        frame:
            background None
            xysize (748, 916)
            padding (22, 20)

            vbox:
                spacing 12
                xfill True

                # 上半：信息区
                viewport:
                    xfill True
                    ysize _info_h
                    mousewheel True
                    draggable True

                    vbox:
                        spacing 12
                        xfill True

                        if not _row:
                            null height 120
                            text "请从左侧选择一件物品查看详情":
                                size 16 color "#a89882" xalign 0.5
                        else:
                            # 品级 + 分类 + 持有数
                            fixed:
                                xysize (704, 24)
                                hbox:
                                    spacing 10
                                    text ("[[" + _row["qname"] + "]]"):
                                        size 14 color _row["qcolor"] bold True
                                    text (("装备：" + equip_slot_label(_row["slot"]) + ("　初始配装" if _row["bound"] else "")) if _row["kind"] == "equip" else ITEM_CAT_LABEL.get(_row["category"], "")):
                                        style "bag_body"
                                if _row["kind"] == "item":
                                    text ("持有 ×%d" % _row["qty"]):
                                        style "bag_body" color "#c9b99e" xalign 1.0

                            text _row["name"]:
                                style "bag_name"
                                color _row["qcolor"]

                            add Solid("#b89352b3") xsize 1.0 ysize 1

                            # 属性与效果明细
                            frame:
                                background Frame("images/ui/bag/inset.png", 8, 8)
                                xfill True
                                padding (14, 12)
                                vbox:
                                    spacing 0
                                    text "属性与效果明细" style "bag_section"
                                    null height 6
                                    for _label, _value in _row["effects"]:
                                        use bag_kv(_label, _value, 656)

                            # 描述
                            frame:
                                background Frame("images/ui/bag/inset.png", 8, 8)
                                xfill True
                                padding (14, 12)
                                text ("{i}" + _row["desc"] + "{/i}"):
                                    size 14 color "#c9b99e"

                            # 装备：当前穿戴
                            if _row["kind"] == "equip":
                                frame:
                                    background Frame("images/ui/bag/inset.png", 8, 8)
                                    xfill True
                                    padding (14, 10)
                                    fixed:
                                        xysize (656, 26)
                                        text ("当前穿戴" if _row["worn_by"] else "当前状态"):
                                            style "bag_body" yalign 0.5
                                        text (char_name(_row["worn_by"]) + "（" + char_roster(_row["worn_by"]).get("title", "") + "）" if _row["worn_by"] else "未装备"):
                                            size 15 xalign 1.0 yalign 0.5
                                            bold True
                                            color ("#6ee7b7" if _row["worn_by"] else "#c9b99e")

                # 下半：操作区（固定高度，内容在区内贴底）
                fixed:
                    xfill True
                    ysize 268
                    vbox:
                            xfill True
                            align (0.0, 1.0)
                            spacing 10

                            add Solid("#8a6d3b40") xsize 1.0 ysize 1

                            if act:
                                hbox:
                                    spacing 10
                                    text ("选择目标：" + ("使用道具" if act == "use" else ("赠予" if act == "gift" else "穿戴装备"))):
                                        size 16 color "#efe4cf" bold True
                                    text ("（" + (_row["name"] if _row else "") + "）"):
                                        style "bag_body" yalign 1.0

                                viewport:
                                    xfill True
                                    ysize 172
                                    mousewheel True
                                    draggable True
                                    vbox:
                                        spacing 6
                                        xfill True
                                        for _t in bag_targets(act, _row["slot"] if _row and _row["kind"] == "equip" else None):
                                            button:
                                                xfill True
                                                padding (14, 8)
                                                background Frame("images/ui/bag/inset.png", 8, 8)
                                                hover_background Frame("images/ui/bag/row_hover.png", 8, 8)
                                                alt ("目标 " + _t["name"])
                                                action [Function(bag_do, act, pick, _t["id"]),
                                                        SetScreenVariable("act", None)]
                                                vbox:
                                                    spacing 2
                                                    xfill True
                                                    fixed:
                                                        xysize (656, 22)
                                                        hbox:
                                                            spacing 8
                                                            text _t["name"] size 16 color "#efe4cf" bold True
                                                            text _t["title"] style "bag_body" size 13 yalign 1.0
                                                        if _t["note"]:
                                                            text _t["note"] size 13 color "#a89882" xalign 1.0
                                                    text _t["line"] size 13 color "#c9b99e"

                                textbutton "取消":
                                    style "bag_btn_dark"
                                    action SetScreenVariable("act", None)

                            elif _row is None:
                                null height 1

                            else:
                                if _row["kind"] == "equip":
                                    hbox:
                                        spacing 10
                                        textbutton "穿戴 / 更换":
                                            style "bag_btn_gold"
                                            xsize 340
                                            sensitive len(recruited_npcs) > 0
                                            action SetScreenVariable("act", "equip")
                                        textbutton "卸下装备":
                                            style "bag_btn_dark"
                                            xsize 340
                                            sensitive bool(_row["worn_by"])
                                            action Function(bag_do, "unequip", pick, None)
                                    text ("这件装备在 " + char_name(_row["worn_by"]) + " 身上，卸下后回到行囊里。" if _row["worn_by"] else "选一名已入队的同伴，把这件装备给她穿上。"):
                                        style "bag_body"
                                elif _row["usable"]:
                                    textbutton "使用道具":
                                        style "bag_btn_gold"
                                        xsize 700
                                        action SetScreenVariable("act", "use")
                                    text "选择使用对象：主角，或已入队的同伴。":
                                        style "bag_body"
                                elif _row["giftable"]:
                                    textbutton "赠予角色":
                                        style "bag_btn_gold"
                                        xsize 700
                                        action SetScreenVariable("act", "gift")
                                    text "送给她能加好感度，东西会从行囊里扣掉。":
                                        style "bag_body"
                                elif _row["category"] == "quest":
                                    frame:
                                        background Frame("images/ui/bag/inset.png", 8, 8)
                                        xfill True
                                        padding (14, 10)
                                        text "任务关键物品，不能使用也不能丢弃。" style "bag_body" color "#c9b99e" xalign 0.5
                                else:
                                    frame:
                                        background Frame("images/ui/bag/inset.png", 8, 8)
                                        xfill True
                                        padding (14, 10)
                                        text "留给药剂调配或委托交付，暂时不能直接用。" style "bag_body" color "#c9b99e" xalign 0.5

    # ================= 底部提示（浮在内容之上，2.5 秒后由 bag_msg 清空） =================
    if bag_msg:
        frame:
            xalign 0.5
            ypos 1006
            background Frame("images/ui/bag/toast.png", 6, 6)
            padding (22, 10)
            text bag_msg size 16 color "#efe4cf"
        timer 2.5 action SetVariable("bag_msg", "")
