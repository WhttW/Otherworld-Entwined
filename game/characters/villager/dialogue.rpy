# characters/vera/dialogue.rpy —— 薇拉的采药支线剧本

label npc_villager:
    scene expression VILLAGE["gate"]["bg"]
    show char_villager at npc_stand
    with dissolve

    villager "「啊……你是要进林子吗？」"
    villager "「等等，等等——能不能顺手带两株草药回来？就长在树根边上，叶子是银灰色的。」"

    if quest_is_done("q_side_herb"):
        villager "「药已经晒上了。等干了，我给孩子们熬一锅。」"
        villager "「真的谢谢你。以前没人肯为这点小事往林子里跑。」"

    elif quest_ready("q_side_herb"):
        villager "「你手上那个……是银灰叶吧？」"
        menu:
            "把草药递给她":
                $ _ok, _lv, _rw = quest_turn_in("q_side_herb")
                "薇拉把草药摊在膝盖上，一片一片挑掉枯叶，动作轻得像在给谁梳头。"
                "获得 [_rw]。"
                if _lv:
                    "等级提升到 Lv.[player.level]。"
                villager "「够了，这些够熬两锅。你手上要是划了口子，也来找我。」"
            "「我再采一点。」":
                villager "「两株就够啦，真的。」"

    elif quest_is_active("q_side_herb"):
        villager "「[quest_progress_text(quest_get('q_side_herb'))]。别往深处去，真的。」"

    elif quest_can_accept("q_side_herb"):
        menu:
            "「好，我帮你采。」":
                $ quest_accept("q_side_herb")
                villager "「太好了！两株就够，多采了也是浪费。」"
                villager "「……你别嫌我啰嗦。上一个肯帮我的人，没从林子里回来。」"
            "「我没空。」":
                villager "「哦……那、那算了。打扰你了。」"

    else:
        villager "「风口上冷，你多穿点。」"

    hide char_villager with dissolve
    return
