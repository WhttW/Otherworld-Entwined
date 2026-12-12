# 14_roster_screen.rpy —— 冒险者名录（角色总览 / 角色详情 / 换装）
#
# 版式照 D:/DownLoad/code_artifact.html 的三栏设计，配色与边框沿用游戏里
# 现有的木质暗金素材（09_ui_style.rpy 同款），头像为统一窗口从立绘裁出的方图。
# 界面本身不含角色硬编码：名单、数值、技能、羁绊、默认配装全部来自角色配置。
#
# **名录只列已入队的同伴**（roster_ids()）：没入队的人不在这里占位，
# 要找她就去村庄里找本人 —— 名册是队伍名单，不是全镇图鉴。

style roster_outer is frame:
    background Frame("images/ui/panel_menu_bg.png", 60, 60)
    padding (36, 24)

style roster_thin is frame:
    background Frame("images/ui/panels/frame_thin.png", 16, 16)
    padding (16, 12)

style roster_card_bg is frame:
    background Frame("images/ui/panels/card_dark.png", 16, 16)
    padding (14, 10)

style roster_button is button:
    background Frame("images/ui/btn_cmd_hover.png", 26, 10, 26, 10)
    hover_background Frame("images/ui/btn_cmd_idle.png", 26, 10, 26, 10)
    padding (16, 9)

style roster_button_text is button_text:
    size 20
    color "#f5efe6"
    hover_color "#3a240f"
    bold True
    outlines [(2, "#120d09", 0, 0)]
    xalign 0.5
    text_align 0.5

style roster_aff_bar is bar:
    left_bar Frame("images/ui/bar_fill_pink.png", 26, 4)
    right_bar Frame("images/ui/bar_slot_bg.png", 26, 4)


screen roster_screen():
    modal True
    zorder 120

    default view = "overview"
    default cid = (roster_ids() or [""])[0]
    default subtab = "combat"
    default invfilter = "all"
    default pick = None
    default msg = ""
    add Solid("#0b0705f2")

    frame style "roster_outer":
        xalign 0.5
        yalign 0.5
        xysize (1860, 1010)

        vbox:
            spacing 12
            xfill True

            # ================= 顶部标题栏 =================
            hbox:
                xfill True
                spacing 14
                add Solid("#c8a045") xsize 6 ysize 52 yalign 0.5
                vbox:
                    spacing 2
                    text "冒险者名录" size 36 color "#ffe4a3" bold True outlines [(2, "#120d09", 0, 0)]
                    text "角色面板总览，装备配置与属性检视" size 17 color "#b9a888" outlines [(1, "#120d09", 0, 0)]
                hbox:
                    xalign 1.0
                    yalign 0.5
                    spacing 18
                    textbutton "关闭":
                        style "roster_button"
                        action Return(True)

            add Solid("#6e5219") xsize 1.0 ysize 2

            # ================= 视图 1：角色总览 =================
            # 三列卡片网格（最初版式）：每行三张，同伴变多就自动换行、可滚动
            if view == "overview":
                $ _ids = roster_ids()

                if not _ids:
                    frame style "roster_thin":
                        xfill True
                        ysize 838
                        vbox:
                            align (0.5, 0.5)
                            spacing 14
                            text "名录里还没有人。" size 26 color "#ffe4a3" bold True xalign 0.5
                            text "去村里找到愿意同行的人，谈妥条件后她才会出现在这里。" size 18 color "#a89b83" xalign 0.5

                viewport:
                    xfill True
                    ysize 838
                    mousewheel True
                    draggable True
                    scrollbars "vertical"

                    vbox:
                        spacing 18
                        xfill True

                        for _r in range(0, len(_ids), 3):
                            hbox:
                                spacing 18
                                xalign 0.0
                                xoffset 28

                                for _cid in _ids[_r:_r + 3]:
                                    $ _cfg = roster_conf(_cid)
                                    $ _st = roster_stats(_cid)
                                    $ _total = _st["total"]

                                    button:
                                        xysize (566, 316)
                                        background Frame("images/ui/panels/card_dark.png", 16, 16)
                                        hover_background Frame("images/ui/panels/cmd_slot_hover.png", 16, 16)
                                        padding (14, 14)
                                        alt ("查看" + char_name(_cid) + "的详情")
                                        action [SetScreenVariable("cid", _cid),
                                                SetScreenVariable("view", "detail"),
                                                SetScreenVariable("pick", None),
                                                SetScreenVariable("invfilter", "all"),
                                                SetScreenVariable("msg", "")]

                                        hbox:
                                            spacing 16

                                            # 左侧立绘式大图：铺满整块
                                            frame:
                                                xysize (150, 288)
                                                padding (0, 0)
                                                background Frame("images/ui/panels/card_dark.png", 16, 16)
                                                add roster_portrait_panel(_cid, 150, 288)

                                            vbox:
                                                spacing 8
                                                xsize 364
                                                yalign 0.5

                                                hbox:
                                                    spacing 10
                                                    text char_name(_cid) size 26 color "#ffe4a3" bold True outlines [(2, "#120d09", 0, 0)]
                                                    text ("Lv." + str(roster_level(_cid))):
                                                        size 16 color "#c8a96e" xalign 1.0 yalign 1.0

                                                text _cfg.get("title", ""):
                                                    size 15 color "#d8c9ab" outlines [(1, "#120d09", 0, 0)]

                                                text ("好感度  " + str(roster_affection(_cid)) + "%"):
                                                    size 16 color "#f3aac8" bold True outlines [(1, "#120d09", 0, 0)]

                                                # HP / MP / CP 三条能量槽
                                                for _k, _lbl, _sty in [("hp", "HP", "fantasy_hp_bar"),
                                                                       ("mp", "MP", "fantasy_mp_bar"),
                                                                       ("cp", "CP", "fantasy_cp_bar")]:
                                                    $ _v = _total.get(_k, 100)
                                                    hbox:
                                                        spacing 6
                                                        xsize 360
                                                        ysize 20
                                                        text _lbl size 14 color "#d8c9ab" bold True yalign 0.5 xsize 24
                                                        bar:
                                                            value StaticValue(_v, _v)
                                                            xysize (258, 12)
                                                            yalign 0.5
                                                            style _sty
                                                        text ("%d/%d" % (_v, _v)):
                                                            size 13 color "#a89b83"
                                                            xalign 1.0
                                                            yalign 0.5

                                                # 四个槽位概览：2×2 排列，名字单行不折
                                                for _sr in range(0, len(ROSTER_SLOTS), 2):
                                                    hbox:
                                                        spacing 8
                                                        for _slot, _label in ROSTER_SLOTS[_sr:_sr + 2]:
                                                            $ _it = roster_item(_cid, _slot)
                                                            $ _col = _it["qcolor"] if _it else "#6d6355"
                                                            frame style "roster_card_bg":
                                                                xysize (176, 46)
                                                                padding (8, 5)
                                                                vbox:
                                                                    spacing 0
                                                                    text _label size 11 color "#9a8f7d"
                                                                    text (_it["name"] if _it else "未装备"):
                                                                        size 12
                                                                        color _col
                                                                        xmaximum 160

            # ================= 视图 2：角色详情与换装 =================
            else:
                # 名录里只有已入队的人；cid 万一失效（比如她不在队里了）就退回第一个
                if cid not in roster_ids():
                    $ cid = (roster_ids() or [""])[0]
                $ _cfg = roster_conf(cid)
                $ _st = roster_stats(cid)
                $ _total = _st["total"]
                $ _bonus = _st["bonus"]
                $ _inv = roster_inventory(invfilter)
                $ _pick = equip_view(equip_find(pick))
                $ _delta = roster_delta(cid, pick) if _pick else {}

                hbox:
                    xfill True
                    spacing 12
                    textbutton "返回角色总览":
                        style "roster_button"
                        action [SetScreenVariable("view", "overview"), SetScreenVariable("msg", "")]
                    # 名录里只有一名同伴时不显示头像快切
                    if len(roster_ids()) > 1:
                        hbox:
                            spacing 8
                            xalign 0.5
                            yalign 0.5
                            for _qid in roster_ids():
                                button:
                                    xysize (60, 60)
                                    background Frame("images/ui/panels/card_dark.png", 16, 16)
                                    hover_background Frame("images/ui/panels/cmd_slot_hover.png", 16, 16)
                                    padding (4, 4)
                                    alt ("切换到 " + char_name(_qid))
                                    action [SetScreenVariable("cid", _qid),
                                            SetScreenVariable("pick", None),
                                            SetScreenVariable("msg", "")]
                                    add roster_avatar(_qid) xysize (50, 50) align (0.5, 0.5)
                    textbutton "恢复默认配装":
                        style "roster_button"
                        action [Function(roster_reset, cid),
                                SetScreenVariable("pick", None),
                                SetScreenVariable("msg", "已恢复 " + char_name(cid) + " 的默认配装")]

                hbox:
                    spacing 18
                    xfill True

                    # ---------- 左：档案、双度、属性、技能 / 羁绊 ----------
                    frame style "roster_thin":
                        xysize (566, 770)
                        vbox:
                            spacing 10
                            xfill True

                            hbox:
                                spacing 14
                                add roster_portrait_panel(cid, 112, 156, keep=0.62) yalign 0.5
                                vbox:
                                    spacing 4
                                    xsize 400
                                    hbox:
                                        spacing 10
                                        text char_name(cid) size 30 color "#ffe4a3" bold True outlines [(2, "#120d09", 0, 0)]
                                        text ("Lv." + str(roster_level(cid))):
                                            size 18 color "#c8a96e" xalign 1.0 yalign 1.0
                                    text _cfg.get("title", "") size 18 color "#d8c9ab" outlines [(1, "#120d09", 0, 0)]
                                    text ("驻留地：" + _cfg.get("location", "")) size 16 color "#a89b83" outlines [(1, "#120d09", 0, 0)]

                            # 好感度 / 奖励关进度
                            frame style "roster_card_bg":
                                xfill True
                                hbox:
                                    xfill True
                                    spacing 16
                                    vbox:
                                        xsize 250
                                        spacing 5
                                        text ("好感度  " + str(roster_affection(cid)) + "/100"):
                                            size 17 color "#f3aac8" bold True
                                        bar:
                                            value StaticValue(roster_affection(cid), 100)
                                            xysize (240, 14)
                                            style "roster_aff_bar"
                                    vbox:
                                        xsize 250
                                        spacing 5
                                        text ("奖励关  " + str(roster_charm(cid)) + "/" + str(HB_CHARM_MAX)):
                                            size 17 color "#ffd573" bold True
                                        bar:
                                            value StaticValue(roster_charm(cid), HB_CHARM_MAX)
                                            xysize (240, 14)
                                            style "fantasy_cp_bar"

                            hbox:
                                xfill True
                                text "综合战斗属性" size 22 color "#ffe4a3" bold True outlines [(1, "#120d09", 0, 0)]

                            # 7 项属性，两列排布
                            for _r in range(0, len(ROSTER_STATS), 2):
                                hbox:
                                    spacing 10
                                    xfill True
                                    for _key, _name, _short, _unit in ROSTER_STATS[_r:_r + 2]:
                                        frame style "roster_card_bg":
                                            xsize 260
                                            hbox:
                                                xfill True
                                                text (_short + " " + _name):
                                                    size 16 color "#b9a888"
                                                    yalign 0.5
                                                    xmaximum 165
                                                hbox:
                                                    xalign 1.0
                                                    yalign 0.5
                                                    spacing 4
                                                    text (str(_total[_key]) + _unit):
                                                        size 18 color "#f5efe6" bold True
                                                    text ("+" + str(_bonus[_key]) if _bonus[_key] >= 0 else str(_bonus[_key])):
                                                        size 15 color ("#8fd08a" if _bonus[_key] >= 0 else "#f09a9a")

                            # 子标签：普通战斗技能 / 特殊互动与羁绊
                            hbox:
                                spacing 10
                                textbutton "战斗技能与S技":
                                    style "roster_button"
                                    action SetScreenVariable("subtab", "combat")
                                textbutton "特殊互动与特性":
                                    style "roster_button"
                                    action SetScreenVariable("subtab", "bond")

                            viewport:
                                xfill True
                                ysize 236
                                mousewheel True
                                draggable True
                                vbox:
                                    spacing 8
                                    if subtab == "combat":
                                        for _sk in char_combat_skill_rows(cid):
                                            frame style "roster_card_bg":
                                                xfill True
                                                vbox:
                                                    spacing 2
                                                    hbox:
                                                        spacing 8
                                                        text _sk["name"] size 19 color "#ffd573" bold True
                                                        text ("（%s） %s" % (_sk["type"], _sk["cost"])):
                                                            size 15 color "#9cd6f0" xalign 1.0 yalign 1.0
                                                    text _sk["desc"] size 15 color "#c8bda5"
                                    else:
                                        for _bt in (_cfg.get("bond_traits") or []):
                                            frame style "roster_card_bg":
                                                xfill True
                                                vbox:
                                                    spacing 2
                                                    hbox:
                                                        spacing 8
                                                        text ("（" + _bt["tag"] + "）") size 15 color "#c084fc"
                                                        text _bt["title"] size 18 color "#ffd573" bold True
                                                    text _bt["desc"] size 15 color "#c8bda5"

                    # ---------- 中：四个装备槽位 ----------
                    frame style "roster_thin":
                        xysize (566, 770)
                        vbox:
                            spacing 12
                            xfill True
                            hbox:
                                xfill True
                                text "当前穿戴装备" size 24 color "#ffe4a3" bold True
                                text "点击槽位筛选仓库" size 16 color "#a89b83" xalign 1.0 yalign 1.0

                            for _slot, _label in ROSTER_SLOTS:
                                $ _it = roster_item(cid, _slot)
                                $ _rcol = _it["qcolor"] if _it else "#8a8072"
                                $ _rname = _it["qname"] if _it else "空"
                                button:
                                    xsize 526
                                    ysize 122
                                    background Frame("images/ui/panels/card_dark.png", 16, 16)
                                    hover_background Frame("images/ui/panels/cmd_slot_hover.png", 16, 16)
                                    padding (14, 10)
                                    alt ("筛选 " + _label)
                                    action [SetScreenVariable("invfilter", _slot),
                                            SetScreenVariable("pick", _it["uid"] if _it else None),
                                            SetScreenVariable("msg", "")]
                                    vbox:
                                        spacing 4
                                        hbox:
                                            xfill True
                                            text _label size 16 color "#b9a888"
                                            text ("（" + _rname + "）"):
                                                size 16 color _rcol xalign 1.0
                                        text (_it["name"] if _it else "（未装备）"):
                                            size 22 color _rcol bold True
                                        text (_it["desc"] if _it else "点击下方仓库里的装备来穿戴"):
                                            size 15 color "#a89b83"
                                        if _it:
                                            text roster_stat_line(_it["stats"]):
                                                size 15 color "#8fd08a"

                            frame style "roster_card_bg":
                                xfill True
                                vbox:
                                    spacing 6
                                    hbox:
                                        xfill True
                                        text "装备共鸣状态" size 20 color "#ffe4a3" bold True
                                    text "穿戴高稀有度装备可大幅提升普通回合制战斗的生存与输出，同时增强「精神耐力」以抵御特殊战斗中的刺激累积。":
                                        size 16 color "#c8bda5"

                    # ---------- 右：装备仓库与对比 ----------
                    frame style "roster_thin":
                        xysize (566, 770)
                        vbox:
                            spacing 10
                            xfill True
                            hbox:
                                xfill True
                                text "行囊装备仓库" size 24 color "#ffe4a3" bold True
                                text ("共 " + str(len(_inv)) + " 件"):
                                    size 16 color "#a89b83" xalign 1.0 yalign 1.0

                            hbox:
                                spacing 4
                                for _f, _fl in [("all", "全部"), ("weapon", "武器"), ("armor", "防具"),
                                                ("accessory", "饰品"), ("relic", "圣物")]:
                                    textbutton _fl:
                                        style "roster_button"
                                        xsize 100
                                        action SetScreenVariable("invfilter", _f)

                            viewport:
                                xfill True
                                ysize 296
                                mousewheel True
                                draggable True
                                vbox:
                                    spacing 6
                                    if not _inv:
                                        frame style "roster_card_bg":
                                            xfill True
                                            text "还没有任何装备。击败怪物掉落的装备会自动出现在这里。":
                                                size 15 color "#a89b83"
                                    for _it in _inv:
                                        $ _rcol = _it["qcolor"]
                                        $ _worn = equip_is_equipped(cid, _it["uid"])
                                        $ _bgimg = "images/ui/panels/cmd_slot_hover.png" if pick == _it["uid"] else "images/ui/panels/card_dark.png"
                                        button:
                                            xsize 526
                                            background Frame(_bgimg, 16, 16)
                                            padding (12, 6)
                                            alt ("选择装备 " + _it["name"])
                                            action SetScreenVariable("pick", _it["uid"])
                                            hbox:
                                                xfill True
                                                spacing 8
                                                vbox:
                                                    xsize 300
                                                    hbox:
                                                        spacing 6
                                                        text ("【" + _it["quality"] + "】") size 15 color _rcol bold True
                                                        text _it["name"] size 19 color _rcol bold True
                                                    text roster_stat_line(_it["stats"]):
                                                        size 14 color "#a89b83"
                                                vbox:
                                                    xsize 190
                                                    xalign 1.0
                                                    spacing 2
                                                    text (_it["qname"] + ("　已穿戴" if _worn else "")):
                                                        size 15 color _rcol xalign 1.0
                                                    text (equip_slot_label(_it["slot"]) + ("　自带" if _it["bound"] else "")):
                                                        size 14 color "#9a8f7d" xalign 1.0

                            frame style "roster_card_bg":
                                xfill True
                                ysize 268
                                vbox:
                                    spacing 6
                                    if _pick:
                                        text ("试穿：" + _pick["name"]):
                                            size 20 color _pick["qcolor"] bold True
                                        text _pick["desc"] size 15 color "#c8bda5"
                                        text "更换后的属性变化" size 16 color "#ffe4a3"
                                        for _r in range(0, len(ROSTER_STATS), 2):
                                            hbox:
                                                spacing 8
                                                xfill True
                                                for _key, _name, _short, _unit in ROSTER_STATS[_r:_r + 2]:
                                                    $ _dv = _delta.get(_key, 0)
                                                    hbox:
                                                        xsize 254
                                                        text _short size 15 color "#b9a888"
                                                        text (("+" + str(_dv)) if _dv > 0 else str(_dv)):
                                                            size 16
                                                            color ("#8fd08a" if _dv > 0 else ("#f09a9a" if _dv < 0 else "#8a8072"))
                                                            xalign 1.0
                                        hbox:
                                            spacing 10
                                            textbutton "确认更换装备":
                                                style "roster_button"
                                                action [Function(roster_equip_item, cid, pick),
                                                        SetScreenVariable("msg", "已为 " + char_name(cid) + " 换上 " + _pick["name"])]
                                            textbutton "卸下该槽位":
                                                style "roster_button"
                                                sensitive bool(roster_item(cid, _pick["slot"]))
                                                action [Function(roster_unequip, cid, _pick["slot"]),
                                                        SetScreenVariable("msg", "已卸下 " + equip_slot_label(_pick["slot"]))]
                                    else:
                                        text "从上方仓库选一件装备" size 20 color "#ffe4a3"
                                        text "选中后可看到与当前穿戴装备的属性差值，再确认更换。":
                                            size 16 color "#a89b83"

            # ================= 底部提示与关闭 =================
            hbox:
                xfill True
                spacing 16
                text msg size 18 color "#ffd573" yalign 0.5 outlines [(1, "#120d09", 0, 0)]
                textbutton "关闭名录":
                    style "roster_button"
                    xalign 1.0
                    action Return(True)
