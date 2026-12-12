# 08_village_events.rpy —— 村庄里的事件：状态页、杂货铺、艾琳、出村战斗
#
# 所有本地交互都由 06_village.rpy 的导航界面抛出，统一在 village_do 里分发。

init python:
    # 价格只有一个来源：items.json 的 price
    POTION_PRICE = item_price("potion")

    def village_buy_potion():
        """买一瓶药水，结果写进 shop_msg 供界面显示"""
        global shop_msg
        if player.gold < POTION_PRICE:
            shop_msg = "老板：「金币不够啊，小子。」"
            return
        player.gold -= POTION_PRICE
        inventory["potion"] = inventory.get("potion", 0) + 1
        shop_msg = "买下一瓶治疗药水，还剩 %d 金。" % player.gold

    def village_party_detail():
        """状态页用：每名出战同伴的（属性行, 技能行），属性行把名字与数值合并到一行以省高度"""
        rows = []
        for npc in nb_active_party():
            stat = "%s　Lv.%d　HP %d/%d　MP %d/%d　CP %d/%d　攻 %d　防 %d" % (
                npc.name, npc.bt_level,
                npc.bt_hp, npc.bt_max_hp, npc.bt_mp, npc.bt_max_mp,
                npc.bt_cp, npc.bt_max_cp, npc.bt_atk, npc.bt_def)
            skills = "　".join("【%s】%dMP" % (sk["name"], sk["cost"])
                              for sk in nb_ally_skills(npc))
            rows.append((stat, skills))
        return rows


default shop_msg = ""


# ---------------- 事件分发 ----------------

label village_do(action):

    if action == "status":
        call screen village_status_screen
        return

    elif action == "quests":
        call screen quest_log_screen
        return

    elif action == "bag":
        # 行囊：道具 / 材料 / 任务品 / 装备统一在 bag_screen（16_bag_screen.rpy）里看与用
        $ bag_msg = ""
        call screen bag_screen
        return

    elif action == "roster":
        # 补一次默认配装（只对已入队同伴生效；初始装备也是常驻实例，卸下后仍在仓库里）
        $ equip_seed_defaults()
        call screen roster_screen
        return

    elif action == "sleep":
        $ player.full_restore()
        $ nb_ally_full_restore()
        $ renpy.force_autosave(take_screenshot=False)
        scene expression VILLAGE["home"]["bg"]
        "你躺回床上，被子有一股潮味。"
        "一觉睡到天光大亮，HP 和 MP 都回满了，同伴的伤也养好了。（已自动存档）"
        return

    elif action == "shop":
        call village_shop
        return

    elif action == "forest":
        call village_forest
        return

    # 角色自己的剧本：由 characters/<id>/character.rpy 的 village.label 指定，
    # 新增村民只填配置，不用往这里加分支
    elif char_get(action) and (char_get(action).get("village") or {}).get("label"):
        call expression char_get(action)["village"]["label"]
        return

    return


# ---------------- 状态页 ----------------

screen village_status_screen():
    modal True
    zorder 100
    add Solid("#00000099")

    frame style "fantasy_outer_frame":
        xalign 0.5
        yalign 0.5
        xysize (1060, 780)
        vbox:
            spacing 14
            xfill True

            # ---------- 标题行 ----------
            hbox:
                spacing 12
                xfill True
                add Solid("#e0b86b") xsize 5 ysize 44 yalign 0.5
                text "角色状态" style "fantasy_title_text" size 38 yalign 0.5
                text ("Lv.%d　经验 %d/%d　金币 %d" % (
                    player.level, player.exp, player.max_exp, player.gold)):
                    size 24 style "fantasy_value_text" xalign 1.0 yalign 0.5

            # ---------- 内容（四人队伍会超长，这里用滚动区） ----------
            viewport:
                ysize 562
                xfill True
                mousewheel True
                draggable True

                vbox:
                    spacing 8
                    xfill True

                    text "主角面板" size 22 color "#c8a96e" outlines [(1, "#120d09", 0, 0)]
                    text ("HP %d / %d　　MP %d / %d" % (
                        player.hp, player.max_hp, player.mp, player.max_mp)):
                        size 24 style "fantasy_value_text"
                    bar:
                        value StaticValue(player.hp, player.max_hp)
                        xsize 880 ysize 20
                        style "fantasy_hp_bar"
                    bar:
                        value StaticValue(player.mp, player.max_mp)
                        xsize 880 ysize 20
                        style "fantasy_mp_bar"
                    text ("攻击 %d　　防御 %d　　体力 %d/%d　　快感 %d/%d" % (
                        player.atk, player.def_,
                        player.stamina, player.max_stamina,
                        player.pleasure, player.max_pleasure)):
                        size 22 style "fantasy_value_text"
                    null height 6

                    text "同伴（普通战斗只有同伴上场，主角在后排指挥）" size 22 color "#c8a96e" outlines [(1, "#120d09", 0, 0)]
                    if recruited_npcs:
                        for _stat, _skills in village_party_detail():
                            vbox:
                                spacing 1
                                text _stat size 21 style "fantasy_value_text"
                                text _skills size 18 color "#9a8f7d" outlines [(1, "#120d09", 0, 0)]
                    else:
                        text "（暂时一个人）" size 22 color "#8a8072" outlines [(1, "#120d09", 0, 0)]
                    null height 6

                    text ("行囊：共 %d 件（顶部的背包图标可查看与使用）" % bag_count()):
                        size 22 color "#c8a96e" outlines [(1, "#120d09", 0, 0)]

            # ---------- 关闭（固定在面板底部，不会被内容挤出去） ----------
            textbutton "关闭" style "map_action_button" action Return(True) xalign 0.5


# ---------------- 杂货铺 ----------------

screen shop_screen():
    modal True
    zorder 100
    add Solid("#00000099")

    frame style "fantasy_outer_frame":
        xalign 0.5
        yalign 0.5
        frame style "fantasy_inner_frame":
            xsize 860
            vbox:
                spacing 12
                hbox:
                    spacing 12
                    add Solid("#e0b86b") xsize 5 ysize 44 yalign 0.5
                    text "杂货铺" style "fantasy_title_text" size 38
                text ("持有金币：%d" % player.gold):
                    size 26 color "#ffd573" outlines [(2, "#120d09", 0, 0)]
                null height 8
                text ("治疗药水　—　%s，售价 %d 金" % (item_effect_text("potion", "，", 1), POTION_PRICE)):
                    size 24 style "fantasy_value_text"
                text ("背包中：%d 瓶" % inventory.get("potion", 0)):
                    size 24 style "fantasy_value_text"
                if shop_msg:
                    text shop_msg size 22 color "#ffd573" outlines [(2, "#120d09", 0, 0)]
                null height 12
                hbox:
                    spacing 24
                    textbutton "买一瓶" style "map_action_button" action Function(village_buy_potion)
                    textbutton "离开" style "map_action_button" action Return(True)


label village_shop:
    $ shop_msg = ""
    scene expression VILLAGE["shop"]["bg"]
    show char_shop_owner at npc_stand
    with dissolve
    if not village_flags["shop_visited"]:
        $ village_flags["shop_visited"] = True
        shopkeeper "「新面孔。药水三十金一瓶，出门前带两瓶，能救命。」"
    else:
        shopkeeper "「又来了？狼牙我这儿也收，不过价钱得问诺拉。」"
    call screen shop_screen
    hide char_shop_owner with dissolve
    return


# ---------------- 与艾琳的相遇 / 收服 ----------------

label village_forest:
    scene expression VILLAGE["gate"]["bg"]

    # 普通战斗只有同伴上场：没有同伴就进不了林子
    if not recruited_npcs:
        "你跨到木栅栏边，树影里立刻传来窸窣声。"
        "你手按在剑柄上，又慢慢松开——真打起来，光靠你一个人不顶事。"
        mc "「得先找个愿意跟我一起进去的人。」"
        return

    "你跨过木栅栏，冷风立刻灌进领口。"
    "树影里有什么东西动了一下。"
    call nb_start_battle
    $ village_loc = "gate"
    return
