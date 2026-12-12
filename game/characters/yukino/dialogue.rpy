# characters/yukino/dialogue.rpy —— 雪之下雪乃 的剧本
#
# 三件事：村口怎么见面、怎么入队（交付 5 瓶治疗药水）、入队后的奖励关。
# 任务状态判断走 scripts/10_quests.rpy 的通用接口，这里只写她说什么。

label village_yukino:
    scene expression VILLAGE["gate"]["bg"]

    if npc_db["yukino"].is_recruited:
        show char_yukino_smile at npc_stand
    else:
        show char_yukino at npc_stand
    with dissolve

    if not npc_db["yukino"].is_recruited:
        # 任务已交付却没入队（老存档 / 异常中断）：补一次入队，别把她卡在门口
        if quest_is_done("q_join_yukino"):
            $ roster_join("yukino", 10)
            "（雪之下雪乃重新站回了你身后。）"
            return
        elif quest_is_active("q_join_yukino") and quest_ready("q_join_yukino"):
            jump yukino_join_offer
        elif quest_is_active("q_join_yukino"):
            yukino "「[quest_progress_text(quest_get('q_join_yukino'))]。」"
            yukino "「……我还没打算改变条件。凑齐了再来。」"
            return
        else:
            jump yukino_first_meet

    # ---- 已在队里：闲聊 + 奖励关 ----
    if hb_last_lose:
        $ renpy.say(yukino, char_h_line("yukino", "rematch_start"))
    else:
        yukino "「林子的事我还在查。你身上的伤，比上次少了两处。」"
        yukino "「……勉强算是有点长进。」"

    menu:
        "「陪我练一场。」（奖励关）":
            call hb_start_battle("yukino")
        "「笔记能给我看看吗？」":
            yukino "「不能。上面记的东西，你看懂了也没用。」"
            "她把笔记本往怀里收了收，语气比刚才轻了一点。"
        "「下次吧。」":
            pass

    hide char_yukino
    with dissolve
    return


# ---------------- 初次见面：她把条件说在前头 ----------------

label yukino_first_meet:
    "村口的栅栏边站着一个人。笔记本摊在臂弯里，笔尖停在半空。"
    "她没有先看你，而是先看了一眼林子。"

    yukino "「……你就是这村子里唯一还敢往林子里走的人？」"
    mc "「你是？」"

    show char_yukino_angry at npc_stand
    with dissolve
    yukino "「雪之下雪乃。来查林子为什么突然躁动。」"
    yukino "「不过在那之前——先让我看看你。」"

    "她的视线从你的斗篷扫到靴子，像在数什么。"

    yukino "「斗篷破了两处，靴子上全是泥，右手还在发抖。」"
    yukino "「带着这种状态进森林，只会变成别人要找的尸体。」"

    mc "「……所以？」"

    show char_yukino at npc_stand
    with dissolve
    yukino "「所以我不打算现在跟你走。给我 5 瓶治疗药水。」"

    mc "「为什么要药水？」"

    yukino "「证明你有余力替自己善后。」"
    yukino "「连补给都算不清的人，进了林子只会拖累我。我讨厌拖累。」"

    menu:
        "「行，我去凑。」":
            $ quest_accept("q_join_yukino")
            yukino "「五瓶，一瓶都不能少。别拿掺了水的糊弄我。」"
            "（任务日志里多了一条：雪之下的条件。）"
        "「凭什么听你的。」":
            yukino "「不凭什么。」"
            "她翻了一页笔记。上面已经写好一行字：『条件：治疗药水 ×5』。"
            yukino "「这件事不由你决定。」"
            $ quest_accept("q_join_yukino")
            "（任务日志里多了一条：雪之下的条件。）"

    hide char_yukino
    with dissolve
    return


# ---------------- 交付 5 瓶治疗药水：契约成立 ----------------

label yukino_join_offer:
    "她把笔记本合上，按住页角，等你先开口。"

    yukino "「五瓶。拿出来了？」"

    menu:
        "把五瓶药水递过去":
            $ _ok, _lv, _rw = quest_turn_in("q_join_yukino")
            if _ok:
                "她一瓶一瓶接过去，对着光看瓶口的封蜡，看完全都塞进自己的行囊。"

                yukino "「……数得挺清楚。看来你不是只会往前冲的莽夫。」"

                show char_yukino_smile at npc_stand
                with dissolve
                yukino "「契约成立。从现在起，我暂时把这副身手借给你。」"

                $ roster_join("yukino", 10)
                "雪之下雪乃加入了队伍。"

                yukino "「先说清楚，我讨厌两件事：拖后腿，和自以为是的温柔。」"
                if _lv:
                    "等级提升到 Lv.[player.level]。"
                "（想再和她较量一场，随时可以在村口找她。）"
            else:
                yukino "「……数目不对。别浪费我的时间。」"
        "「再等一等。」":
            yukino "「药水放久了会失效。别拖。」"

    hide char_yukino
    with dissolve
    return


# ---------------- 特殊战斗：开场 ----------------

label hb_intro_yukino:
    scene expression VILLAGE["gate"]["bg"]
    "她把笔记本塞进行囊，抬手把鬓角别到耳后。"

    yukino "「既然你有闲心做这种事——」"
    yukino "「那就让我看看，你的耐力是不是也跟补给一样准备充分。」"
    return


# ---------------- 特殊战斗：她先撑不住 ----------------

label hb_win_yukino:
    yukino "「……哈啊……是我判断失误。你的耐力比我预估的高一档。」"
    yukino "「别笑。下次我会重新校准的。」"
    return


# ---------------- 特殊战斗：你先撑不住 ----------------

label hb_lose_yukino:
    yukino "「就这样？」"
    yukino "「药水只能治伤，治不了这种地方。……下次别再来丢人了。」"
    return
