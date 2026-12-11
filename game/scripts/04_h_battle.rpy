# 04_h_battle.rpy —— 战斗H系统（第一阶段只保留收服接口，hb_ 前缀）
#
# 第二阶段规划（本阶段不实现，仅保留接口与数据位）：
#   1. 循环播放 movies/ 下的 5 秒 .webm（VP9）作为体位状态机；
#   2. 区分「我方主动体位」与「敌方女上位拘束」两种状态；
#   3. 快感条 / 体力条 / 倍速播放 / 右键隐藏 UI。
# 数据位已就绪：player.stamina、player.pleasure、npc.h_pleasure、npc.h_videos。

default hb_npc = None

label hb_start_battle(npc_id):
    $ hb_npc = npc_db[npc_id]

    "你向 [hb_npc.name] 发起了挑战。"

    menu:
        "迎上去（模拟战斗H胜利，收服 NPC）":
            $ hb_npc.recruit()
            if npc_id not in recruited_npcs:
                $ recruited_npcs.append(npc_id)
            "[hb_npc.name] 喘着气别过头去，最后还是点了头。"
            "她加入了你。好感度 [hb_npc.affection] / 100。"
            "从下次战斗开始，可以使用【[hb_npc.assist_skill_name]】助战。"
            return

        "后退一步（撤退）":
            "你退开了半步，[hb_npc.name] 的眼神从戒备变成了……一点失望。"
            "「想清楚了再来。」"
            return
