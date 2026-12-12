# 10_quests.rpy —— 任务系统：数据表、进度引擎、任务日志界面
#
# 设计要点：
#   1. 任务本身是**数据**（QUEST_DB），引擎只认 objective 的 kind：
#        kill   —— 击败指定敌人（target=None 表示任意敌人）
#        item   —— 背包里持有指定道具
#        level  —— 主角等级
#        battle —— 累计战斗胜利次数
#      加新任务只需要往 QUEST_DB 里加一条，界面与进度不用改。
#   2. 任务状态只存一个字典 quest_states[qid] = "active" / "done"，
#      没记录 = 未接取；"可交付" 由 objective 实时算出来，不落存档。
#   3. 交付时消耗 item 类目标（按 need 数量扣），金币/经验/道具奖励一次性发放。

init python:

    def item_name(iid):
        """道具显示名（item_info 在 02_player_data.rpy 里定义）"""
        return item_info.get(iid, (iid, ""))[0]

    class Quest:
        """一条任务：目标 + 奖励 + 前后置关系"""

        def __init__(self, qid, title, giver, kind, detail, objectives, reward,
                     prev=None, next_q=None, min_level=1):
            self.id = qid
            self.title = title
            self.giver = giver          # NPC id：chief / reception / villager ...
            self.kind = kind            # main 主线 / side 支线
            self.detail = detail        # 日志里的任务描述
            self.objectives = objectives
            self.reward = reward
            self.prev = prev            # 前置任务 id
            self.next_q = next_q        # 后续任务 id
            self.min_level = min_level

        def reward_text(self):
            parts = []
            if self.reward.get("gold"):
                parts.append("%d 金币" % self.reward["gold"])
            if self.reward.get("exp"):
                parts.append("%d 经验" % self.reward["exp"])
            for iid, cnt in self.reward.get("items", {}).items():
                parts.append("%s ×%d" % (item_name(iid), cnt))
            return "　".join(parts) or "—"

    QUEST_DB = [
        # ---------------- 主线：村长 奥兰 ----------------
        Quest("q_main_01", "林子的异动", "chief", "main",
              "村长说，今年林子边缘的魔物比往年躁动得多。先清掉井边那窝史莱姆，"
              "让村子喘口气，也让他看看你的身手。",
              [dict(kind="kill", target="森林史莱姆", need=2, text="讨伐森林史莱姆")],
              dict(gold=80, exp=60), next_q="q_main_02"),

        Quest("q_main_02", "狼群的哨兵", "chief", "main",
              "史莱姆退下去之后，狼开始往村口靠。村长要你截住它们的前哨，"
              "别让它们把村子围起来。",
              [dict(kind="kill", target="暗影狼", need=2, text="击退暗影狼")],
              dict(gold=120, exp=100, items={"potion": 1}),
              prev="q_main_01", next_q="q_main_03"),

        Quest("q_main_03", "带回来的证据", "chief", "main",
              "村长想弄明白这些东西到底是什么来路：带 3 颗狼牙、2 块史莱姆凝胶回来，"
              "他要拿去给镇上的老学士看看。",
              [dict(kind="item", target="wolf_fang", need=3, text="狼牙"),
               dict(kind="item", target="slime_gel", need=2, text="史莱姆凝胶")],
              dict(gold=200, exp=150, items={"potion": 2}),
              prev="q_main_02"),

        # ---------------- 支线：委托板 · 诺拉 ----------------
        Quest("q_side_gel", "炼金房缺料", "reception", "side",
              "诺拉的委托板上贴着一张单子：炼金房急着要三块史莱姆凝胶，"
              "价钱给得比平时高。",
              [dict(kind="item", target="slime_gel", need=3, text="史莱姆凝胶")],
              dict(gold=90, exp=40)),

        Quest("q_side_fang", "牙匠的订单", "reception", "side",
              "镇上来的牙匠点名要狼牙做刀柄。诺拉说，这单她抽两成，剩下都归你。",
              [dict(kind="item", target="wolf_fang", need=2, text="狼牙")],
              dict(gold=70, exp=35)),

        # ---------------- 支线：村口 · 雪之下雪乃（入队条件） ----------------
        Quest("q_join_yukino", "雪之下的条件", "yukino", "side",
              "村口那位自称雪之下的少女只肯开出条件：拿出 5 瓶治疗药水，她才肯同行。"
              "「连自己的伤都处置不好的人，只会拖累我。」",
              [dict(kind="item", target="potion", need=5, text="治疗药水")],
              dict(exp=40)),

        # ---------------- 支线：村口 · 薇拉 ----------------
        Quest("q_side_herb", "晒药需要人手", "villager", "side",
              "薇拉要两株林间草药。她说晒干了能给孩子驱寒，"
              "顺手采的也行，别为了这个往林子深处钻。",
              [dict(kind="item", target="herb", need=2, text="林间草药")],
              dict(gold=60, exp=30, items={"potion": 1})),
    ]

    QUEST_INDEX = {q.id: q for q in QUEST_DB}

    # ---------------- 进度读取 ----------------

    def quest_get(qid):
        return QUEST_INDEX.get(qid)

    def quest_state(qid):
        """None = 未接取 / active / done"""
        return quest_states.get(qid)

    def quest_prev_done(q):
        return q.prev is None or quest_states.get(q.prev) == "done"

    def quest_is_active(qid):
        return quest_states.get(qid) == "active"

    def quest_is_done(qid):
        return quest_states.get(qid) == "done"

    def quest_can_accept(qid):
        q = quest_get(qid)
        if q is None:
            return False
        return (quest_states.get(qid) is None
                and quest_prev_done(q)
                and player.level >= q.min_level)

    def quest_obj_progress(obj):
        """返回 (已完成数, 需要数)"""
        kind = obj["kind"]
        if kind == "kill":
            tgt = obj.get("target")
            have = quest_kills.get(tgt or "__any__", 0)
        elif kind == "item":
            have = inventory.get(obj["target"], 0)
        elif kind == "level":
            have = player.level
        elif kind == "battle":
            have = quest_battles
        else:
            have = 0
        return min(have, obj["need"]), obj["need"]

    def quest_obj_lines(q):
        """[(文本, 当前, 需要, 是否完成), ...]"""
        out = []
        for obj in q.objectives:
            have, need = quest_obj_progress(obj)
            out.append((obj["text"], have, need, have >= need))
        return out

    def quest_ready(qid):
        q = quest_get(qid)
        if q is None or quest_states.get(qid) != "active":
            return False
        return all(ok for (_t, _h, _n, ok) in quest_obj_lines(q))

    def quest_progress_text(q):
        """一行摘要，给追踪面板用：史莱姆凝胶 1/3"""
        parts = []
        for text, have, need, _ok in quest_obj_lines(q):
            parts.append("%s %d/%d" % (text, have, need))
        return "　".join(parts)

    # ---------------- 状态变更 ----------------

    def quest_accept(qid):
        global quest_tracked
        q = quest_get(qid)
        if q is None or not quest_can_accept(qid):
            return False
        quest_states[qid] = "active"
        if not quest_tracked or not quest_is_active(quest_tracked):
            quest_tracked = qid
        # 任务附带的物品（items.json 里 from_quest 指定的，如委托信）随接取直接进包
        for iid, cnt in ITEM_QUEST_GIFTS.get(qid, {}).items():
            inventory[iid] = inventory.get(iid, 0) + cnt
        return True

    def quest_turn_in(qid):
        """交付：消耗素材、发奖励、标记完成。返回 (是否成功, 是否升级, 奖励文本)"""
        global quest_tracked
        q = quest_get(qid)
        if q is None or not quest_ready(qid):
            return False, False, ""
        for obj in q.objectives:
            if obj["kind"] == "item":
                inventory[obj["target"]] = max(
                    0, inventory.get(obj["target"], 0) - obj["need"])
        reward = q.reward
        player.gold += reward.get("gold", 0)
        leveled = player.gain_exp(reward.get("exp", 0))
        for iid, cnt in reward.get("items", {}).items():
            inventory[iid] = inventory.get(iid, 0) + cnt
        quest_states[qid] = "done"
        if quest_tracked == qid:
            quest_tracked = None
            if q.next_q and quest_can_accept(q.next_q):
                quest_tracked = q.next_q
        return True, leveled, q.reward_text()

    def quest_track(qid):
        global quest_tracked
        quest_tracked = qid

    # ---------------- 战斗钩子 ----------------

    def quest_record_victory(enemies):
        """战斗胜利后累计击杀数（供 kill / battle 类目标使用）"""
        global quest_battles
        quest_battles += 1
        quest_kills["__any__"] = quest_kills.get("__any__", 0) + len(enemies)
        for foe in enemies:
            quest_kills[foe.name] = quest_kills.get(foe.name, 0) + 1

    def quest_victory_lines(enemies):
        """战后提示：哪些进行中的任务因为这一战推进了"""
        lines = []
        names = set(foe.name for foe in enemies)
        for q in QUEST_DB:
            if not quest_is_active(q.id):
                continue
            hit = False
            for obj in q.objectives:
                if obj["kind"] == "kill" and (obj.get("target") in names
                                              or obj.get("target") is None):
                    hit = True
            if not hit:
                continue
            if quest_ready(q.id):
                lines.append("【%s】目标达成，回去交付吧。" % q.title)
            else:
                lines.append("【%s】%s" % (q.title, quest_progress_text(q)))
        return lines

    # ---------------- 列表（日志/追踪用） ----------------

    def quest_list_rows():
        """任务日志左侧列表：进行中 → 可接取 → 已完成"""
        rows = []
        for q in QUEST_DB:
            if quest_is_active(q.id):
                rows.append((0, q))
        for q in QUEST_DB:
            if quest_can_accept(q.id):
                rows.append((1, q))
        for q in QUEST_DB:
            if quest_is_done(q.id):
                rows.append((2, q))
        return rows

    def quest_default_selection():
        for q in QUEST_DB:
            if quest_is_active(q.id):
                return q.id
        for q in QUEST_DB:
            if quest_can_accept(q.id):
                return q.id
        for q in QUEST_DB:
            if quest_is_done(q.id):
                return q.id
        return None

    def quest_state_tag(qid):
        if quest_is_done(qid):
            return "已完成"
        if quest_is_active(qid):
            return "可交付" if quest_ready(qid) else "进行中"
        if quest_can_accept(qid):
            return "可接取"
        return "未解锁"

    # ---------------- 头顶任务标记（素材：D:/Game/npc/图标，压到 160×160） ----------------

    QUEST_MARKER_IMG = {
        "avail": "images/ui/icons/quest_avail.png",      # 「!」有可接的任务
        "busy": "images/ui/icons/quest_busy.png",        # 「?」有进行中 / 可交付的任务
        "recruit": "images/ui/icons/quest_recruit.png",  # 红心：特殊 NPC 可收服
    }

    def npc_quest_marker(npc_id):
        """这位 NPC 头顶该挂哪个标记：avail / busy / recruit / None"""
        avail = ready = active = False
        for q in QUEST_DB:
            if q.giver != npc_id:
                continue
            if quest_can_accept(q.id):
                avail = True
            if quest_is_active(q.id):
                active = True
                if quest_ready(q.id):
                    ready = True
        if avail:
            return "avail"
        if ready or active:
            return "busy"
        # 可收服同伴还没入队时挂红心（初始角色开局就在队里，自然不会挂）
        entry = npc_db.get(npc_id) if isinstance(npc_db, dict) else None
        if entry is not None and getattr(entry, "is_recruited", True) is False:
            return "recruit"
        return None


# ---------------- 任务状态 ----------------

default quest_states = {}          # qid -> "active" / "done"
default quest_kills = {}           # 敌人名 -> 击杀数；"__any__" 为总数
default quest_battles = 0          # 累计战斗胜利次数
default quest_tracked = None       # 当前追踪的任务 id


# ---------------- 任务日志界面 ----------------

screen quest_log_screen():
    modal True
    zorder 110
    add Solid("#000000aa")

    default sel = quest_default_selection()

    frame style "fantasy_outer_frame":
        xalign 0.5
        yalign 0.5
        xysize (1200, 820)
        vbox:
            spacing 14
            xfill True

            hbox:
                spacing 12
                xfill True
                add Solid("#e0b86b") xsize 5 ysize 44 yalign 0.5
                text "任务日志" style "fantasy_title_text" size 38 yalign 0.5
                text ("金币 %d　Lv.%d" % (player.gold, player.level)):
                    size 22 style "fantasy_value_text" xalign 1.0 yalign 0.5

            hbox:
                spacing 18
                xfill True

                # ---------- 左：任务列表 ----------
                frame style "fantasy_panel_sm":
                    xsize 372
                    ysize 632
                    viewport:
                        ysize 600
                        mousewheel True
                        draggable True
                        vbox:
                            spacing 8
                            if not quest_list_rows():
                                text "还没有任何任务。" size 21 color "#8a8072" outlines [(1, "#120d09", 0, 0)]
                            for _rank, _q in quest_list_rows():
                                $ _tag = quest_state_tag(_q.id)
                                $ _tag_color = ("#8fd08a" if _tag == "可交付"
                                                else ("#ffd573" if _tag == "可接取"
                                                      else ("#f0e4cc" if _tag == "已完成"
                                                            else "#e8dcc4")))
                                button:
                                    style "quest_row"
                                    selected (sel == _q.id)
                                    action SetScreenVariable("sel", _q.id)
                                    alt ("任务 " + _q.title)
                                    # 左侧 4px 彩条区分主线/支线，右侧文字整体居中
                                    hbox:
                                        xfill True
                                        yalign 0.5
                                        spacing 10
                                        add Solid("#e0b86b" if _q.kind == "main" else "#9ec27a"):
                                            xysize (4, 46)
                                            yalign 0.5
                                        fixed:
                                            xfill True
                                            ysize 58
                                            vbox:
                                                align (0.5, 0.5)
                                                spacing 3
                                                text _q.title style "quest_row_text" xalign 0.5
                                                # 选中行是金色底，状态文字改深色并去掉描边，免得糊成一团
                                                if sel == _q.id:
                                                    text _tag size 17 color "#4a3110" xalign 0.5
                                                else:
                                                    text _tag size 17 color _tag_color outlines [(2, "#120d09", 0, 0)] xalign 0.5

                # ---------- 右：任务详情 ----------
                frame style "fantasy_panel_sm":
                    xfill True
                    ysize 632
                    if sel is None:
                        text "（左侧还没有任务）" size 22 color "#8a8072" outlines [(1, "#120d09", 0, 0)] align (0.5, 0.5)
                    else:
                        $ _q = quest_get(sel)
                        vbox:
                            spacing 10
                            xfill True
                            text _q.title style "fantasy_title_text" size 34
                            text ("委托人：%s　奖励：%s" % (npc_name(_q.giver), _q.reward_text())):
                                size 21 style "fantasy_value_text"
                            text _q.detail:
                                size 21 style "fantasy_body_text"
                                xmaximum 700
                                line_spacing 6
                            null height 4
                            text "目标" size 21 color "#c8a96e" outlines [(1, "#120d09", 0, 0)]
                            for _text, _have, _need, _ok in quest_obj_lines(_q):
                                hbox:
                                    spacing 10
                                    # 完成态用小方块标记（字体子集不带 ✔ 这类符号，直接画更保险）
                                    add Solid("#8fd08a" if (_ok or quest_is_done(sel)) else "#8a7a58"):
                                        xysize (14, 14)
                                        yalign 0.5
                                    text ("%s　%s" % (_text, "已交付" if quest_is_done(sel) else "%d / %d" % (_have, _need))):
                                        size 21 color ("#8fd08a" if (_ok or quest_is_done(sel)) else "#f5efe6") outlines [(2, "#120d09", 0, 0)]
                            null height 10
                            # 日志只作查看：接取与交付都要找委托人当面谈
                            text "接取与交付，请去找委托人当面谈。":
                                size 19
                                color "#a89579"
                                outlines [(1, "#120d09", 0, 0)]

            textbutton "关闭":
                style "map_action_button"
                xalign 0.5
                action Return(True)
