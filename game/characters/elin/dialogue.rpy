# characters/elin/dialogue.rpy —— 艾琳的专属剧本
#
# 只放「和艾琳有关」的台词与分支：村庄相遇、特殊战斗的开场与结算。
# 特殊战斗的通用流程（数值、回合、界面）在 scripts/04_h_battle.rpy，
# 这里只负责她这个人说什么。
#
# 入队规则：艾琳是初始角色（roster.starting），开局就在队里；
# 特殊战斗是入队之后的奖励关，胜负都不影响她是否跟随你。
# 以后新增角色也走同一个入口：对话里调 roster_join(cid)。

label village_elin:
    scene expression VILLAGE["square"]["bg"]
    # 村庄界面里的立绘会随屏幕一起收起，对话要自己把人摆回来
    if npc_db["elin"].is_recruited:
        show char_elin_smile at npc_stand
    else:
        show char_elin at npc_stand

    # 兜底：如果她因为剧情/老存档还没入队，一次对话就直接结伴，不用打特殊战斗
    if not npc_db["elin"].is_recruited:
        elin "「……你就是那个每天往林子里钻的人？」"
        mc "「你是谁？」"
        elin "「艾琳。村里的药师。你上次带回来的草，一半是不能吃的。」"
        mc "「……抱歉。」"
        elin "「道歉没用。以后进林子叫上我——打不过的东西，别硬碰。」"
        $ roster_join("elin", 10)
        "艾琳加入了队伍。普通战斗里由她上场，你只在后排指挥。"
        return

    if not village_flags["elin_met"]:
        $ village_flags["elin_met"] = True
        elin "「回来了？把伤口给我看看。」"
        "她拉过你的手腕，动作熟练得不像在关心人，倒像在检查药材。"
        elin "「装备我替你收在行囊里了，出门别空着手。」"
    else:
        if hb_last_lose:
            $ renpy.say(elin, char_h_line("elin", "rematch_start"))
        else:
            elin "「还想再来一次？」"

    menu:
        "「陪我练一场。」（奖励关）":
            call hb_start_battle("elin")
        "「下次吧。」":
            elin "「随便你。别死在林子里，我还得去收尸。」"

    return


# ---------------- 特殊战斗：开场 ----------------
# 开场那句挑衅已经由 hb_prepare() 放进右侧气泡，这里只补叙述与规则说明。

label hb_intro_elin:
    "她把你按在椅背上，木椅腿在地上蹭出一声轻响。"
    mc "「……这算什么规矩。」"
    elin "「规矩是我定的。你只要还扛得住，想慢多久都行。」"
    return


# ---------------- 特殊战斗：她先撑不住 ----------------

label hb_win_elin:
    elin "「……这次算你撑住了。」"
    "她起身去倒水，耳根还红着，却偏要装作不在意。"
    "（这是入队后的奖励关，胜负都不会改变她已在你队里的事实。）"
    return


# ---------------- 特殊战斗：你先撑不住 ----------------
# 战败的嘲讽已经由结算弹进气泡，这里补叙述与提升方向。

label hb_lose_elin:
    "她松开手，起身去倒水，背影看不出一点喘息。"
    "（提升等级带来的精力与忍耐，会让你扛得更久；战斗中多用「冷静忍耐」压住耐性。）"
    return
