# characters/chief/dialogue.rpy —— 村长的主线任务剧本
#
# 任务状态判断走 scripts/10_quests.rpy 的通用接口，这里只写他说什么。

label npc_chief:
    scene expression VILLAGE["square"]["bg"]
    show char_chief at npc_stand
    with dissolve

    if quest_is_done("q_main_03"):
        chief "「老学士回信了。他说那不是林子自己长出来的东西。」"
        chief "「先歇两天吧，小子。往后要跑的路，还长着呢。」"

    elif quest_ready("q_main_03"):
        chief "「东西带来了？」"
        chief "「狼牙三颗、凝胶两块——摆到桌上来，让我看看。」"
        menu:
            "把材料放到桌上":
                $ _ok, _lv, _rw = quest_turn_in("q_main_03")
                "村长把狼牙一颗一颗摆成一排，指腹在牙尖上蹭了蹭，眉头越皱越紧。"
                chief "「……和我在旧书上见过的一模一样。这不是野兽该长的牙。」"
                "获得 [_rw]。"
                if _lv:
                    "等级提升到 Lv.[player.level]。"
                chief "「明天我去一趟镇上。你守着村子，别乱跑。」"
            "「我再确认一下。」":
                chief "「行。别拖太久，这东西放久了会发臭。」"

    elif quest_is_active("q_main_03"):
        chief "「三颗狼牙，两块凝胶。」"
        chief "「[quest_progress_text(quest_get('q_main_03'))]。差一件都别来。」"

    elif quest_can_accept("q_main_03"):
        chief "「狼退了，可它们没走远。我总觉得有东西在后面赶它们。」"
        chief "「带 3 颗狼牙、2 块史莱姆凝胶回来。我要拿去给镇上的老学士看看。」"
        menu:
            "「我去。」":
                $ quest_accept("q_main_03")
                chief "「小心点。牙要完整的，别砍碎了。」"
            "「再等等。」":
                chief "「嗯。命比什么都金贵。」"

    elif quest_ready("q_main_02"):
        chief "「狼群安静了？」"
        menu:
            "「前哨都清了。」":
                $ _ok, _lv, _rw = quest_turn_in("q_main_02")
                "村长从怀里摸出一个小布袋，倒出几枚还带着体温的金币。"
                chief "「拿着。村里能给的就这么多了。」"
                "获得 [_rw]。"
                if _lv:
                    "等级提升到 Lv.[player.level]。"
                chief "「不过……它们退得太整齐了。整齐得不像野兽。」"
            "「还没清干净。」":
                chief "「那就再去。别让它们把村子围起来。」"

    elif quest_is_active("q_main_02"):
        chief "「狼还在村口转。」"
        chief "「[quest_progress_text(quest_get('q_main_02'))]。砍倒它们，别让它们看见火光。」"

    elif quest_can_accept("q_main_02"):
        chief "「史莱姆退了，狼却往前挪了。」"
        chief "「截住它们的前哨，两只就够。让它们知道这村子有人守。」"
        menu:
            "「交给我。」":
                $ quest_accept("q_main_02")
                chief "「狼比史莱姆快，别背对它们。」"
            "「我准备一下。」":
                chief "「去吧。井边有水，先喝一口。」"

    elif quest_ready("q_main_01"):
        chief "「井边清净了？」"
        menu:
            "「都清掉了。」":
                $ _ok, _lv, _rw = quest_turn_in("q_main_01")
                "村长数出八十枚金币，一枚一枚按在你手心里。"
                chief "「不多，但这是村里拿得出的数。」"
                "获得 [_rw]。"
                if _lv:
                    "等级提升到 Lv.[player.level]。"
                chief "「……你先别急着走。有件事，我得跟你说。」"
            "「还剩几只。」":
                chief "「那就再去一趟。井水是全村人喝的。」"

    elif quest_is_active("q_main_01"):
        chief "「井边那窝史莱姆还在。」"
        chief "「[quest_progress_text(quest_get('q_main_01'))]。清干净了再来找我。」"

    elif quest_can_accept("q_main_01"):
        chief "「你就是那个每天往林子里钻的小子吧。」"
        chief "「今年林子不对劲。先是井边冒出一窝史莱姆，然后是狼。」"
        chief "「清掉两只史莱姆，让我看看你能不能顶事。」"
        menu:
            "「我接了。」":
                $ quest_accept("q_main_01")
                chief "「好。别硬碰，打不过就跑——跑回来也算本事。」"
                "（任务日志里多了一条：林子的异动。）"
            "「凭什么听你的。」":
                chief "「凭这口井是全村的。你喝的水，也在里头。」"

    else:
        chief "「林子里的事，慢慢来。」"
        chief "「村里人不怕魔物，怕的是没人肯站到前面。」"

    hide char_chief with dissolve
    return
