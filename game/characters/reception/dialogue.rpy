# characters/nora/dialogue.rpy —— 诺拉的委托板剧本

label npc_reception:
    scene expression VILLAGE["shop"]["bg"]
    show char_reception at npc_stand
    with dissolve

    reception "「欢迎——啊，是那位往林子里跑的。要看委托板吗？」"
    reception "「我这儿什么单子都收：炼金房缺料、牙匠要货、谁家孩子又把门钥匙丢了。」"

    menu:
        "看看委托板":
            reception "「都在板上了，自己挑。挑好了跟我说一声，我给你登记。」"
            call screen quest_log_screen
        "「炼金房的单子还在吗？」" if quest_can_accept("q_side_gel"):
            reception "「在。三块史莱姆凝胶，九十金。」"
            menu:
                "「接了。」":
                    $ quest_accept("q_side_gel")
                    reception "「记上了。凝胶要新鲜的，别放馊了。」"
                "「再想想。」":
                    reception "「随你。单子我再贴两天。」"
        "「牙匠要狼牙？」" if quest_can_accept("q_side_fang"):
            reception "「两颗，七十金。他做刀柄，讲究得很。」"
            menu:
                "「接了。」":
                    $ quest_accept("q_side_fang")
                    reception "「好嘞。牙要整的，缺角的他不要。」"
                "「下次。」":
                    reception "「那我先压着。」"
        "交委托":
            if quest_ready("q_side_gel"):
                $ _ok, _lv, _rw = quest_turn_in("q_side_gel")
                reception "「哟，动作挺快。称过了，足三块。」"
                "获得 [_rw]。"
                if _lv:
                    "等级提升到 Lv.[player.level]。"
            if quest_ready("q_side_fang"):
                $ _ok2, _lv2, _rw2 = quest_turn_in("q_side_fang")
                reception "「牙不错。牙匠看了得笑。」"
                "获得 [_rw2]。"
                if _lv2:
                    "等级提升到 Lv.[player.level]。"
            if not quest_ready("q_side_gel") and not quest_ready("q_side_fang"):
                reception "「手上没有能交的单子吧？那你得先去林子里跑一趟。」"
        "「没什么事。」":
            reception "「那你站这儿干嘛，快去吧。」"

    hide char_reception with dissolve
    return
