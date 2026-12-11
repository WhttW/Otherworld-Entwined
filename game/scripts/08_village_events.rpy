# 08_village_events.rpy —— 村庄里的事件：状态页、杂货铺、艾琳、出村战斗
#
# 所有本地交互都由 06_village.rpy 的导航界面抛出，统一在 village_do 里分发。

init python:
    POTION_PRICE = 30

    def village_buy_potion():
        """买一瓶药水，结果写进 shop_msg 供界面显示"""
        global shop_msg
        if player.gold < POTION_PRICE:
            shop_msg = "老板：「金币不够啊，小子。」"
            return
        player.gold -= POTION_PRICE
        inventory["potion"] = inventory.get("potion", 0) + 1
        shop_msg = "买下一瓶治疗药水，还剩 %d 金。" % player.gold


default shop_msg = ""


# ---------------- 事件分发 ----------------

label village_do(action):

    if action == "status":
        call screen village_status_screen
        return

    elif action == "sleep":
        $ player.full_restore()
        $ renpy.force_autosave(take_screenshot=False)
        scene expression VILLAGE["home"]["bg"]
        "你躺回床上，被子有一股潮味。"
        "一觉睡到天光大亮，HP 和 MP 都回满了。（已自动存档）"
        return

    elif action == "shop":
        call village_shop
        return

    elif action == "elin":
        call village_elin
        return

    elif action == "forest":
        call village_forest
        return

    return


# ---------------- 状态页 ----------------

screen village_status_screen():
    modal True
    zorder 100
    add Solid("#00000099")

    frame:
        xalign 0.5
        yalign 0.5
        xsize 940
        padding (46, 36)
        vbox:
            spacing 10
            text "状态" size 38 color "#c9a4ff"
            text ("Lv.%d      经验 %d / %d      金币 %d" % (
                player.level, player.exp, player.max_exp, player.gold)) size 26
            null height 10

            text "普通战斗面板" size 22 color "#9b9bae"
            text ("HP %d / %d          MP %d / %d" % (
                player.hp, player.max_hp, player.mp, player.max_mp)) size 26
            bar value StaticValue(player.hp, player.max_hp) xsize 840 ysize 16
            text ("攻击 %d          防御 %d" % (player.atk, player.def_)) size 24
            null height 8

            text "H 战斗面板（预留，第二阶段启用）" size 22 color "#9b9bae"
            text ("体力 %d / %d          快感 %d / %d" % (
                player.stamina, player.max_stamina,
                player.pleasure, player.max_pleasure)) size 24
            text ("技巧 %d          忍耐 %d" % (player.technique, player.endurance)) size 24
            null height 8

            text "同伴" size 22 color "#9b9bae"
            if recruited_npcs:
                for line in village_party_lines():
                    text line size 22
            else:
                text "（暂时一个人）" size 22 color "#777788"
            null height 8
            text ("背包：治疗药水 %d 瓶" % inventory.get("potion", 0)) size 22 color "#9b9bae"
            null height 14
            textbutton "关闭" action Return(True) xalign 0.5


# ---------------- 杂货铺 ----------------

screen shop_screen():
    modal True
    zorder 100
    add Solid("#00000099")

    frame:
        xalign 0.5
        yalign 0.5
        xsize 860
        padding (46, 36)
        vbox:
            spacing 12
            text "杂货铺" size 38 color "#e8c48a"
            text ("持有金币：%d" % player.gold) size 26
            null height 8
            text ("治疗药水　—　回复 50 HP，售价 %d 金" % POTION_PRICE) size 24
            text ("背包中：%d 瓶" % inventory.get("potion", 0)) size 24
            if shop_msg:
                text shop_msg size 22 color "#a678ff"
            null height 12
            hbox:
                spacing 24
                textbutton "买一瓶" action Function(village_buy_potion)
                textbutton "离开" action Return(True)


label village_shop:
    $ shop_msg = ""
    scene expression VILLAGE["shop"]["bg"]
    if not village_flags["shop_visited"]:
        $ village_flags["shop_visited"] = True
        shopkeeper "「新面孔。药水三十金一瓶，出门前带两瓶，能救命。」"
    call screen shop_screen
    return


# ---------------- 与艾琳的相遇 / 收服 ----------------

label village_elin:
    scene expression VILLAGE["square"]["bg"]

    if npc_db["elin"].is_recruited:
        elin "「回来了？把伤口给我看看。」"
        "她拉过你的手腕，动作熟练得不像在关心人，倒像在检查药材。"
        return

    if not village_flags["elin_met"]:
        $ village_flags["elin_met"] = True
        elin "「……你就是那个每天往林子里钻的人？」"
        mc "「你是谁？」"
        elin "「艾琳。村里的药师。你上次带回来的草，一半是不能吃的。」"
        mc "「……抱歉。」"
        elin "「道歉没用。让我看看你的身手——打不过的东西，别硬碰。」"
    else:
        elin "「还想再来一次？」"

    menu:
        "「来吧。」":
            call hb_start_battle("elin")
        "「下次吧。」":
            elin "「随便你。别死在林子里，我还得去收尸。」"

    return


# ---------------- 出村战斗 ----------------

label village_forest:
    scene expression VILLAGE["gate"]["bg"]
    "你跨过木栅栏，冷风立刻灌进领口。"
    "树影里有什么东西动了一下。"
    call nb_start_battle
    $ village_loc = "gate"
    return
