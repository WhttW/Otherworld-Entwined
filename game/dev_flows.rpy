# dev_flows.rpy —— UI 流程测试（开发期回归用，不参与正式游戏流程）
# 运行方式：renpy.exe . test flow_shop / flow_battle / flow_round / flow_levelup / flow_edges

testcase flow_shop:
    $ renpy.full_restart()
    $ _test.transition_timeout = 0.05
    $ _test.timeout = 25
    click "开始游戏"
    advance until screen "village_screen"
    $ player.gold = 100
    $ dev_make_test_allies()
    $ recruited_npcs = ["elin", "kain", "lilith", "mia"]
    click "前往 村中心广场"
    advance until screen "village_screen"
    # 四人状态页
    click "查看状态"
    pause 0.5
    $ renpy.screenshot("_f_status4.png")
    click "关闭"
    advance until screen "village_screen"
    # 商店购买
    click "前往 杂货铺"
    advance until screen "village_screen"
    click "看看货架"
    advance until screen "shop_screen"
    $ _gold_before = player.gold
    $ _potion_before = inventory.get("potion", 0)
    click "买一瓶"
    pause 0.3
    $ assert POTION_PRICE == item_price("potion") and POTION_PRICE > 0, POTION_PRICE
    $ assert player.gold == _gold_before - POTION_PRICE, "购买后金币未按道具表价格扣：%s -> %s" % (_gold_before, player.gold)
    $ assert inventory.get("potion", 0) == _potion_before + 1, "购买后药水数量不对"
    $ renpy.screenshot("_f_shop_bought.png")
    click "离开"
    advance until screen "village_screen"


testcase flow_battle:
    $ renpy.full_restart()
    $ _test.transition_timeout = 0.05
    $ _test.timeout = 25
    click "开始游戏"
    advance until screen "village_screen"
    click "前往 村中心广场"
    advance until screen "village_screen"
    $ dev_recruit("elin")
    # 立绘 / 技能 / 面板全部来自角色表，战斗脚本里不再按角色名写死
    $ assert char_nb_sprite("elin") == "characters/elin/images/elin_back.png", char_nb_sprite("elin")
    $ assert [sk["name"] for sk in nb_ally_skills(npc_db["elin"])] == ["草药投掷", "治愈之风", "星辉庇护"], nb_ally_skills(npc_db["elin"])
    $ assert nb_ally_special(npc_db["elin"])["name"] == "自然复苏领域", nb_ally_special(npc_db["elin"])
    $ assert nb_ally_base("elin", 1) == dict(hp=140, mp=90, atk=24, def_=10), nb_ally_base("elin", 1)
    $ assert len(char_combat_skill_rows("elin")) == 4, char_combat_skill_rows("elin")
    click "前往 村口"
    advance until screen "village_screen"
    click "走进森林外围"
    advance until screen "nb_battle_screen"

    # 固定两只敌人，方便验证目标切换与技能
    $ nb_enemies = [nb_Enemy("森林史莱姆", 90, 16, 6, 55, 22, "char_slime", 1, "images/char/battle_slime.png", 0), nb_Enemy("暗影狼", 150, 24, 10, 95, 45, "char_wolf", 3, "images/char/battle_wolf.png", 1)]
    $ nb_target_index = 0
    $ renpy.restart_interaction()
    pause 0.3

    # 切换目标到暗影狼
    click "选择目标 暗影狼"
    pause 0.2
    $ assert nb_target_index == 1, "点击名匾没有切换目标"

    # 用技能打一下，确认伤害落在暗影狼身上
    $ _wolf_hp = nb_enemies[1].hp
    $ _mp_before = nb_party[0].bt_mp
    click "选择 艾琳"
    click "技能"
    pause 0.2
    click "草药投掷"
    pause 0.3
    $ assert nb_enemies[1].hp < _wolf_hp, "技能没有对目标造成伤害（%s -> %s）" % (_wolf_hp, nb_enemies[1].hp)
    $ assert nb_party[0].bt_mp == _mp_before - 12, "技能 MP 消耗不对"
    $ renpy.screenshot("_f_battle_skill.png")

    # 逃跑回村
    click "选择 艾琳"
    click "逃跑"
    advance until screen "village_screen"

    # 再进一次，用普攻打完拿结算；掉落池临时改成必掉 SR，验证掉落入库
    $ _drop_pool_backup = dict(EQUIP_DROP_POOLS.get("森林史莱姆") or {})
    $ EQUIP_DROP_POOLS["森林史莱姆"] = dict(chance=1.0, items=["wp_herb_staff"], weights={"SR": 100})
    $ _bag_before_drop = len(equipment_bag)
    click "走进森林外围"
    advance until screen "nb_battle_screen"
    $ nb_enemies = [nb_Enemy("森林史莱姆", 40, 16, 6, 55, 22, "char_slime", 1, "images/char/battle_slime.png", 1)]
    $ renpy.restart_interaction()
    $ _gold0 = player.gold
    $ _exp0 = player.exp
    for i in range(20):
        if eval nb_phase != "player":
            break
        click "选择 艾琳"
        click "普攻"
        pause 0.2
    advance until screen "village_screen"
    $ assert player.gold > _gold0, "胜利后金币未增加（%s）" % player.gold
    $ assert len(equipment_bag) == _bag_before_drop + 1, equipment_bag
    $ assert equipment_bag[-1]["quality"] == "SR", equipment_bag[-1]
    $ EQUIP_DROP_POOLS["森林史莱姆"] = _drop_pool_backup
    $ renpy.screenshot("_f_after_battle.png")


testcase flow_vfx:
    # 技能特效 + 目标选择：点敌人立绘能换目标，单体技打选中的那只，S技上特写
    $ renpy.full_restart()
    $ _test.transition_timeout = 0.05
    $ _test.timeout = 35
    click "开始游戏"
    advance until screen "village_screen"
    click "前往 村中心广场"
    advance until screen "village_screen"
    $ dev_recruit("elin")
    $ dev_recruit("yukino")
    click "前往 村口"
    advance until screen "village_screen"
    click "走进森林外围"
    advance until screen "nb_battle_screen"

    $ nb_enemies = [nb_Enemy("森林史莱姆", 400, 10, 4, 40, 20, "char_slime", 1, "images/char/battle_slime.png", 0), nb_Enemy("暗影狼", 600, 10, 4, 60, 30, "char_wolf", 3, "images/char/battle_wolf.png", 1)]
    $ nb_target_index = 0
    $ renpy.restart_interaction()
    pause 0.3

    # 点立绘换目标（以前只能点头顶那块名牌）
    click "锁定 暗影狼"
    pause 0.2
    $ assert nb_target_index == 1, "点击敌人立绘没有切换目标：%s" % nb_target_index

    # 雪乃的「冷语破防」：打当前目标，并播 vfx_frost_critique
    $ _yi = [i for i, n in enumerate(nb_party) if n.id == "yukino"][0]
    $ _wolf0 = nb_enemies[1].hp
    click "选择 雪之下雪乃"
    click "技能"
    pause 0.2
    click "冷语破防"
    $ assert nb_enemies[1].hp < _wolf0, "技能没有打在选中的暗影狼身上"
    $ assert nb_vfx_list and nb_vfx_list[0]["id"] == "vfx_frost_critique", nb_vfx_list
    # 落点必须是 int：float 在 Ren'Py 位置属性里是「屏幕比例」，会把特效推出画面
    $ assert isinstance(vfx_pos("vfx_frost_critique", None)[0], int), vfx_pos("vfx_frost_critique", None)
    # 测试步骤之间有空档，按 t=0.2 重放一次，保证截到的是动画中段（alpha 已满）
    $ renpy.hide_screen("nbvfx_vfx_frost_critique", layer="screens")
    $ renpy.show_screen("nb_vfx_item", vid="vfx_frost_critique",
                        t0=time.time() - 0.2 * vfx_dur("vfx_frost_critique"),
                        pos=nb_vfx_list[0]["pos"], _tag="nbvfx_vfx_frost_critique", _layer="screens")
    $ renpy.restart_interaction()
    pause 0.1
    $ renpy.screenshot("_f_vfx_skill.png")
    pause 0.8
    $ assert not nb_vfx_list, "特效放过没有清掉：%s" % nb_vfx_list

    # S技：奥义特写 + 冰莲爆发同时上（两支持效各一个时长，取最长的）
    $ nb_round_done = []
    $ nb_party[_yi].bt_cp = 100
    $ _wolf1 = nb_enemies[1].hp
    $ renpy.restart_interaction()
    pause 0.2
    click "选择 雪之下雪乃"
    click "S技"
    pause 0.2
    $ assert [v["id"] for v in nb_vfx_list] == ["vfx_ult_cutin", "vfx_absolute_zero"], nb_vfx_list
    $ assert nb_enemies[1].hp < _wolf1, "S技没有造成伤害"
    $ renpy.screenshot("_f_vfx_special.png")
    pause 1.5
    $ assert not nb_vfx_list, nb_vfx_list

    # 艾琳的奥义是 type 全体 + target all：两只一起掉血，CP 清零
    $ nb_round_done = []
    $ nb_party[0].bt_cp = 100
    $ _hp0 = [e.hp for e in nb_enemies]
    $ renpy.restart_interaction()
    pause 0.2
    click "选择 艾琳"
    click "S技"
    pause 0.35
    $ assert nb_enemies[0].hp < _hp0[0] and nb_enemies[1].hp < _hp0[1], [e.hp for e in nb_enemies]
    $ assert nb_party[0].bt_cp == 0, nb_party[0].bt_cp


testcase flow_round:
    $ renpy.full_restart()
    $ _test.transition_timeout = 0.05
    $ _test.timeout = 25
    click "开始游戏"
    advance until screen "village_screen"
    click "前往 村中心广场"
    advance until screen "village_screen"
    $ dev_recruit("elin")
    click "前往 村口"
    advance until screen "village_screen"
    click "走进森林外围"
    advance until screen "nb_battle_screen"

    $ dev_make_test_allies()
    $ recruited_npcs = ["elin", "kain", "lilith", "mia"]
    $ nb_party = nb_active_party()
    $ nb_enemies = [nb_Enemy("练手木桩", 9999, 60, 10, 0, 0, "char_slime", 1, "images/char/battle_slime.png", 1)]
    $ renpy.restart_interaction()
    $ nb_target_index = 0
    $ renpy.restart_interaction()
    pause 0.3

    # 逐个同伴出手，验证行动顺序与"全员动完敌人才反击"
    click "选择 艾琳"
    click "普攻"
    pause 0.2
    $ assert nb_round_done == ["elin"], "第一位同伴行动后记录不对：%s" % nb_round_done

    click "选择 凯恩"
    click "普攻"
    pause 0.2
    $ assert nb_round_done == ["elin", "kain"], "第二位同伴行动后记录不对：%s" % nb_round_done

    click "选择 莉莉丝"
    click "普攻"
    pause 0.2
    $ assert nb_round_done == ["elin", "kain", "lilith"], "第三位同伴行动后记录不对：%s" % nb_round_done
    $ _turn_before = nb_turn

    click "选择 米娅"
    click "普攻"
    pause 0.3
    $ assert nb_round_done == [], "一轮结束后行动记录没有清空：%s" % nb_round_done
    $ assert nb_turn == _turn_before + 1, "一轮结束后回合数没有 +1：%s -> %s" % (_turn_before, nb_turn)
    $ assert any(n.bt_hp < n.bt_max_hp for n in nb_party), "敌人反击没有造成伤害"
    $ renpy.screenshot("_f_round.png")

    # 已经行动过的同伴不能重复出手（打完一轮后重选应可用，这里只验证菜单会重新出现）
    click "选择 艾琳"
    pause 0.2
    $ assert nb_selected_idx == 0, "新一轮无法再选中同伴"


testcase flow_levelup:
    $ renpy.full_restart()
    $ _test.transition_timeout = 0.05
    $ _test.timeout = 25
    click "开始游戏"
    advance until screen "village_screen"
    click "前往 村中心广场"
    advance until screen "village_screen"
    $ dev_recruit("elin")
    click "前往 村口"
    advance until screen "village_screen"
    click "走进森林外围"
    advance until screen "nb_battle_screen"

    # 差 5 点经验升级，打完必升
    $ player.exp = 95
    $ nb_enemies = [nb_Enemy("森林史莱姆", 30, 16, 6, 55, 22, "char_slime", 1, "images/char/battle_slime.png", 1)]
    $ renpy.restart_interaction()
    pause 0.2
    for i in range(10):
        if eval nb_phase != "player":
            break
        click "选择 艾琳"
        click "普攻"
        pause 0.2
    advance until screen "village_screen"
    $ assert player.level == 2, "战斗后没有升级：Lv.%s exp=%s" % (player.level, player.exp)
    $ assert player.hp == player.max_hp, "升级后 HP 没有回满"
    pause 0.2
    $ renpy.screenshot("_f_levelup.png")

    # 回家睡觉：同伴回满 + 自动存档
    click "前往 村中心广场"
    advance until screen "village_screen"
    click "前往 家"
    advance until screen "village_screen"
    $ _dmg_party = [n.bt_hp for n in nb_active_party()]
    click "睡一觉（回满状态）"
    advance until screen "village_screen"
    $ assert all(n.bt_hp == n.bt_max_hp for n in nb_active_party()), "睡觉没有把同伴回满：%s" % [n.bt_hp for n in nb_active_party()]
    $ assert len(renpy.list_saved_games()) > 0, "睡觉没有产生自动存档"
    $ renpy.save("zz_test_manual")
    $ assert "zz_test_manual" in [s[0] if isinstance(s, tuple) else s for s in renpy.list_saved_games()], "手动存档失败"
    $ renpy.unlink_save("zz_test_manual")


testcase flow_edges:
    $ renpy.full_restart()
    $ _test.transition_timeout = 0.05
    $ _test.timeout = 25
    click "开始游戏"
    advance until screen "village_screen"
    click "前往 村中心广场"
    advance until screen "village_screen"

    # ① 没有同伴时进林子：只能旁白，不能开战（临时清空队伍验证兜底）
    $ _party_backup = list(recruited_npcs)
    $ recruited_npcs = []
    click "前往 村口"
    advance until screen "village_screen"
    click "走进森林外围"
    pause 0.5
    $ assert nb_phase == "idle", "没有同伴却进入了战斗：%s" % nb_phase
    advance until screen "village_screen"
    $ recruited_npcs = _party_backup

    # ② 艾琳是初始角色：开局就在队里，不用打特殊战斗
    click "前往 村中心广场"
    advance until screen "village_screen"
    $ assert npc_db["elin"].is_recruited, "初始角色没有入队"
    $ assert "elin" in recruited_npcs, recruited_npcs
    click "和艾琳说话"
    pause 0.5
    $ renpy.screenshot("_elin_dialog.png")
    advance until screen "choice"
    click "「下次吧。」"
    advance until screen "village_screen"

    # ③ 战败流程：金币扣 10%，同伴被扶起
    click "前往 村口"
    advance until screen "village_screen"
    click "走进森林外围"
    advance until screen "nb_battle_screen"
    $ player.gold = 100
    $ nb_enemies = [nb_Enemy("远古巨兽", 99999, 9999, 0, 0, 0, "char_wolf", 9, "images/char/battle_wolf.png", 1)]
    $ renpy.restart_interaction()
    $ nb_party[0].bt_hp = 1
    $ renpy.restart_interaction()
    pause 0.2
    click "选择 艾琳"
    click "普攻"
    pause 0.3
    $ assert nb_phase == "defeat", "全员倒下没有判定战败：%s" % nb_phase
    advance until screen "village_screen"
    $ assert player.gold == 90, "战败没有扣 10%% 金币：%s" % player.gold
    $ assert nb_active_party()[0].bt_hp > 0, "战败后同伴没有被扶起"
    $ renpy.screenshot("_f_after_defeat.png")


testcase flow_quest:
    $ renpy.full_restart()
    $ _test.transition_timeout = 0.05
    $ _test.timeout = 25
    click "开始游戏"
    advance until screen "village_screen"
    click "前往 村中心广场"
    advance until screen "village_screen"

    # 先收服艾琳（普通战斗需要同伴上场）
    $ dev_recruit("elin")
    pause 0.4
    $ renpy.screenshot("_q_square.png")

    # 村长给主线任务
    click "和村长 奥兰说话"
    advance until screen "choice"
    click "「我接了。」"
    advance until screen "village_screen"
    $ assert quest_is_active("q_main_01"), "村长没有给出主线任务"
    $ assert quest_tracked == "q_main_01", "接取后没有自动追踪"
    pause 0.3
    $ renpy.screenshot("_q_tracked.png")

    # 任务日志
    click "任务"
    pause 0.5
    $ renpy.screenshot("_q_log.png")
    click "关闭"
    advance until screen "village_screen"

    # 打两只史莱姆推进任务
    click "前往 村口"
    advance until screen "village_screen"
    pause 0.4
    $ renpy.screenshot("_q_gate.png")
    click "走进森林外围"
    advance until screen "nb_battle_screen"
    $ nb_enemies = [nb_Enemy("森林史莱姆", 30, 16, 6, 55, 22, "char_slime", 1, "images/char/battle_slime.png", 0), nb_Enemy("森林史莱姆", 30, 16, 6, 55, 22, "char_slime", 1, "images/char/battle_slime.png", 1)]
    $ renpy.restart_interaction()
    for i in range(20):
        if eval nb_phase != "player":
            break
        click "选择 艾琳"
        click "普攻"
        pause 0.2
    advance until screen "village_screen"
    $ assert quest_kills.get("森林史莱姆", 0) >= 2, "击杀数没有记进任务进度"
    $ assert quest_ready("q_main_01"), "打完两只史莱姆后任务还没变成可交付"

    # 回去交任务
    click "前往 村中心广场"
    advance until screen "village_screen"
    $ _gold_before = player.gold
    click "和村长 奥兰说话"
    advance until screen "choice"
    click "「都清掉了。」"
    advance until screen "village_screen"
    $ assert quest_is_done("q_main_01"), "交任务后状态没变成已完成"
    $ assert player.gold >= _gold_before + 80, "任务奖励金币没到账"
    $ assert quest_can_accept("q_main_02"), "后续任务没有解锁"
    pause 0.3
    $ renpy.screenshot("_q_done.png")


testcase flow_npc:
    $ renpy.full_restart()
    $ _test.transition_timeout = 0.05
    $ _test.timeout = 25
    click "开始游戏"
    advance until screen "village_screen"
    click "前往 村中心广场"
    advance until screen "village_screen"
    pause 0.4
    $ renpy.screenshot("_q_recruit.png")
    click "前往 村口"
    advance until screen "village_screen"
    pause 0.4
    $ renpy.screenshot("_q_gate.png")

    # 薇拉：接采药支线
    click "和薇拉说话"
    advance until screen "choice"
    click "「好，我帮你采。」"
    advance until screen "village_screen"
    $ assert quest_is_active("q_side_herb"), "薇拉没有给出采药委托"

    # 铁匠：钱不够时应给出提示而不是扣钱
    $ _gold0 = player.gold
    click "和铁匠 格伦说话"
    advance until screen "choice"
    click "「打。」"
    advance until screen "village_screen"
    $ assert player.gold == _gold0, "金币不够时铁匠却收了钱"

    # 给足条件再强化一次
    $ player.gold = 500
    $ inventory["wolf_fang"] = 4
    $ _atk0 = player.atk
    click "和铁匠 格伦说话"
    advance until screen "choice"
    click "「打。」"
    advance until screen "village_screen"
    $ assert player.atk == _atk0 + 3, "强化后攻击力没有提升"
    $ assert player.gold == 380, "强化扣款不对：%s" % player.gold
    $ assert inventory["wolf_fang"] == 2, "强化没有消耗狼牙"

    # 诺拉：委托板
    click "前往 村中心广场"
    advance until screen "village_screen"
    click "前往 杂货铺"
    advance until screen "village_screen"
    $ renpy.screenshot("_q_shop.png")
    click "和诺拉说话"
    advance until screen "choice"
    click "看看委托板"
    advance until screen "quest_log_screen"
    pause 0.4
    $ renpy.screenshot("_q_board.png")
    click "关闭"
    advance until screen "village_screen"


testcase flow_questlog:
    # 任务日志只查看：点选不改状态；接取 / 交付必须走 NPC 对话
    $ renpy.full_restart()
    $ _test.transition_timeout = 0.05
    $ _test.timeout = 25
    click "开始游戏"
    advance until screen "village_screen"
    click "前往 村中心广场"
    advance until screen "village_screen"
    click "前往 杂货铺"
    advance until screen "village_screen"
    click "和诺拉说话"
    advance until screen "choice"
    click "看看委托板"
    advance until screen "quest_log_screen"

    # 日志里点选任务：只切换右侧详情，不能接取 / 交付
    click "任务 炼金房缺料"
    pause 0.2
    $ assert not quest_is_active("q_side_gel"), "日志里点一下就把任务接了"
    $ assert not quest_is_done("q_side_gel"), "日志里点一下就把任务交了"
    $ renpy.screenshot("_q_log_done.png")
    click "关闭"
    advance until screen "village_screen"

    # 回到诺拉面前接单
    click "和诺拉说话"
    advance until screen "choice"
    click "「炼金房的单子还在吗？」"
    advance until screen "choice"
    click "「接了。」"
    advance until screen "village_screen"
    $ assert quest_is_active("q_side_gel"), "对话里接不到委托"

    # 备好素材，再当面交货
    $ inventory["slime_gel"] = 5
    $ _gold0 = player.gold
    click "和诺拉说话"
    advance until screen "choice"
    click "交委托"
    advance until screen "village_screen"
    $ assert quest_is_done("q_side_gel"), "对话里交不了委托"
    $ assert inventory["slime_gel"] == 2, "交付没有扣除素材：%s" % inventory["slime_gel"]
    $ assert player.gold == _gold0 + 90, "支线奖励金币不对：%s" % player.gold


testcase flow_special:
    # 特殊战斗：回合制（玩家出手一次 -> 她还手一次）+ 属性硬抗 + 挂机增长 + 奖励关进度
    $ renpy.full_restart()
    $ _test.transition_timeout = 0.05
    $ _test.timeout = 120        # 招式动画多，机器慢时 75 秒会不够
    click "开始游戏"
    advance until screen "village_screen"
    click "前往 村中心广场"
    advance until screen "village_screen"
    click "和艾琳说话"
    advance until screen "choice"
    click "「陪我练一场。」（奖励关）"
    advance until screen "hb_battle_screen"

    # 开场：她先爆发一次（wave 从 1 跳到 2），技能固定草油手交，射精条按 0.75 抗性起步
    $ assert hb_wave == 2, hb_wave
    $ assert hb_skill == "hb_warm_oil_hand", "开场不是草油手交：%s" % hb_skill
    $ assert hb_react in [hb_wrap(x) for x in char_h_lines("elin", "battle_start")], "开场台词不是角色配置里的：%s" % hb_react
    $ assert 3 < player.pleasure < 14, player.pleasure
    $ assert abs(hb_resist() - 0.75) < 0.001, hb_resist()
    $ assert hb_movie_size() == (560, 800), hb_movie_size()
    $ assert hb_video.startswith("characters/elin/videos/"), hb_video
    $ assert len(char_skill_videos("elin", hb_current_skill())) >= 3, char_skill_videos("elin", hb_current_skill())
    $ assert hb_can_act(), "开场就该轮到玩家"
    pause 0.25
    $ renpy.screenshot("_sp_start.png")

    # 干等：她不会再主动出招（严格回合制），只有双槽在自然爬升
    $ _e0 = player.pleasure
    $ _s0 = hb_npc.h_pleasure
    $ _w0 = hb_wave
    $ _sk0 = hb_skill
    pause 6.0
    $ assert player.pleasure > _e0, "挂机没有自然增长：%s -> %s" % (_e0, player.pleasure)
    $ assert hb_npc.h_pleasure > _s0, "满足度没有同步爬升：%s -> %s" % (_s0, hb_npc.h_pleasure)
    $ assert hb_wave == _w0, "玩家不动她还在出招：%s -> %s" % (_w0, hb_wave)
    $ assert hb_skill == _sk0, "玩家不动她换了招：%s -> %s" % (_sk0, hb_skill)
    $ assert hb_can_act(), "干等之后该轮到玩家"

    # 回合制：玩家出手 -> 立刻锁住输入 -> 她还手一次 -> 解锁
    $ _e0 = player.pleasure
    $ _w0 = hb_wave
    click "冷静忍耐"
    pause 0.15
    $ assert player.pleasure < _e0, "冷静没有降压：%s -> %s" % (_e0, player.pleasure)
    $ assert hb_guard_until > time.time(), "冷静没有给抗压"
    $ assert not hb_can_act(), "出手之后没有锁住输入，可以连点"
    $ assert hb_movie_off, "玩家出手后动画没停住"
    $ _lk = hb_lock_until
    # 锁定期内连点：既不生效，也不会把她这一轮顶掉（直接调指令验证守卫）
    $ _e1 = player.pleasure
    $ _w1 = hb_wave
    $ hb_do("rush")
    $ assert hb_lock_until == _lk, "连点刷了锁定：%s -> %s" % (_lk, hb_lock_until)
    $ assert hb_wave == _w1, "连点让她多打了一轮：%s -> %s" % (_w1, hb_wave)
    # 射精条本身会随时间自然爬升，所以只校验"加速状态没被打开"这种确定的事实
    $ assert not hb_rush_on(), "锁定期内连点还生效了（加速被打开）"
    $ assert player.pleasure - _e1 < 2.0, "锁定期内连点把射精条推得太狠：%s -> %s" % (_e1, player.pleasure)
    pause 1.5
    $ assert hb_wave == _w0 + 1, "她没有还手：%s -> %s" % (_w0, hb_wave)
    $ assert not hb_movie_off, "她出手后动画没有重新开播"
    $ assert hb_movie_name.startswith("hb_live_"), "动画没换新实例：%s" % hb_movie_name
    $ assert hb_can_act(), "她的回合演完还不解锁"
    $ assert hb_react != "", "操作或还手后都没有对白"

    # 多视频 + 多台词：连续打几手，动画与台词都应该换过花样
    $ _vids = set()
    $ _lines = set()
    for _round in range(4):
        $ _vids.add(hb_video)
        $ _lines.add(hb_react)
        click "冷静忍耐"
        pause 1.7
    $ _vids.add(hb_video)
    $ _lines.add(hb_react)
    $ assert len(_vids) >= 2, "技能没有随机换视频：%s" % _vids
    $ assert len(_lines) >= 2, "台词没有随机：%s" % _lines

    # 主动爱抚：主要推她的满足度（4 + 0.35×技巧）
    $ _s0 = hb_npc.h_pleasure
    click "揉胸挑逗"
    pause 0.15
    $ assert hb_npc.h_pleasure >= _s0 + 7.0, "爱抚推满足度不够：%s -> %s" % (_s0, hb_npc.h_pleasure)
    $ renpy.screenshot("_sp_react.png")
    pause 0.5
    $ renpy.screenshot("_sp_turn.png")
    pause 1.2
    $ renpy.screenshot("_sp_resume.png")

    # 加速迎合：双槽狂飙 + 进入加速状态
    $ _e1 = player.pleasure
    click "加速迎合"
    pause 0.15
    $ assert hb_rush_until > time.time(), "加速没有生效"
    $ assert player.pleasure > _e1, "加速没有推射精条"
    $ assert not hb_can_act(), "加速后没有锁住输入"
    pause 1.6

    # 草药反制：给她的自然满足度加速
    click "草药反制"
    pause 0.15
    $ assert hb_salve_until > time.time(), "草药反制没有生效"
    $ assert hb_react != "", "草药反制后她没有对白"
    pause 1.6

    # 收栏：折叠后操作按钮消失，还能再展开
    click "收起操作栏"
    pause 0.1
    $ assert hb_fold, "操作栏没有收起"
    pause 0.1
    $ renpy.screenshot("_sp_fold.png")
    click "操"
    pause 0.1
    $ assert not hb_fold, "操作栏没有展开"

    # 差分：把满足度推到边上，再爱抚一下就赢（奖励关第一段）
    $ hb_npc.h_pleasure = 96.0
    click "揉胸挑逗"
    pause 0.2
    $ assert hb_result == "win", hb_result
    pause 0.3
    $ renpy.screenshot("_sp_win.png")
    click "结束"
    advance until screen "village_screen"
    $ assert hb_charm == 1, hb_charm
    $ assert npc_db["elin"].is_recruited, "奖励关不该改变入队状态"
    $ assert "elin" in recruited_npcs, recruited_npcs

    # 战败线：射精条顶到边上就输，奖励关进度不涨，她还会嘲讽一句
    click "和艾琳说话"
    advance until screen "choice"
    click "「陪我练一场。」（奖励关）"
    advance until screen "hb_battle_screen"
    $ player.pleasure = float(hb_ej_max()) - 0.5
    click "加速迎合"
    pause 0.2
    $ assert hb_result == "lose", hb_result
    $ assert hb_charm == 1, "战败不该涨奖励关进度：%s" % hb_charm
    $ assert hb_react in [hb_wrap(x) for x in char_h_lines("elin", "player_defeat")], "战败台词不是角色配置里的：%s" % hb_react
    pause 0.2
    $ renpy.screenshot("_sp_lose.png")
    click "结束"
    advance until screen "village_screen"

    # 第二段、第三段奖励关：只推进进度，队伍状态不变
    for _round in range(2):
        click "和艾琳说话"
        advance until screen "choice"
        click "「陪我练一场。」（奖励关）"
        advance until screen "hb_battle_screen"
        $ hb_npc.h_pleasure = 96.0
        click "揉胸挑逗"
        pause 0.2
        $ assert hb_result == "win", hb_result
        click "结束"
        advance until screen "village_screen"
    $ assert hb_charm == HB_CHARM_MAX, hb_charm
    $ assert npc_db["elin"].is_recruited, "奖励关跑完她仍在队里"
    $ assert "elin" in recruited_npcs, recruited_npcs
    pause 0.3
    $ renpy.screenshot("_sp_after.png")


testcase flow_roster:
    $ renpy.full_restart()
    $ _test.transition_timeout = 0.05
    $ _test.timeout = 25
    click "开始游戏"
    advance until screen "village_screen"

    # 名录只列已入队的同伴：雪之下还没入队，名录里根本不出现（不是锁定卡）
    $ assert roster_ids() == ["elin"], roster_ids()
    $ assert roster_all_ids() == ["elin", "yukino"], roster_all_ids()
    # 没入队的人不会凭空生成她的初始装备
    $ assert not roster_recruited("yukino")
    $ assert roster_item("yukino", "weapon") is None, roster_item("yukino", "weapon")
    $ assert not [i for i in equipment_bag if i["uid"].startswith("def_yukino")], equipment_bag
    $ assert len(EQUIPMENT_DB) == 16, len(EQUIPMENT_DB)
    $ assert roster_avatar("elin") == "characters/elin/images/avatar.png", roster_avatar("elin")
    $ assert roster_portrait("elin") == "characters/elin/images/char_elin_normal.png", roster_portrait("elin")
    $ assert roster_item("elin", "weapon")["item"] == "wp_herb_staff"
    $ assert roster_recruited("elin") == True
    $ assert "elin" in recruited_npcs, recruited_npcs
    # 等级 / 面板只有一个来源：名录上的等级与战斗面板都是 player.level 算出来的
    $ assert roster_level("elin") == player.level, (roster_level("elin"), player.level)
    $ assert roster_stats("elin")["total"]["hp"] == nb_ally_base("elin", player.level)["hp"] + roster_stats("elin")["bonus"]["hp"]
    $ assert roster_stats("elin")["total"]["def"] == nb_ally_base("elin", player.level)["def_"] + roster_stats("elin")["bonus"]["def"]
    # 初始装备：入队默认穿戴，是真实实例；名录仓库里同样列出来（正穿着的由界面标「已穿戴」）
    $ assert len(equipment_bag) == 4, equipment_bag
    $ assert all(roster_item("elin", _s) and roster_item("elin", _s)["bound"] for _s, _l in ROSTER_SLOTS)
    $ assert len(roster_inventory()) == 4, roster_inventory()
    $ assert all(equip_is_equipped("elin", v["uid"]) for v in roster_inventory()), roster_inventory()

    # 名录立绘：裁切框比例必须与目标一致（否则会被横向压扁）
    $ _sz = _roster_src_size(roster_portrait("elin"))
    $ _box = _roster_crop_box(_sz, 150, 288)
    $ assert abs(_box[2] / float(_box[3]) - 150.0 / 288.0) < 0.01, _box
    $ _box_keep = _roster_crop_box(_sz, 112, 156, keep=0.62)
    $ assert _box_keep[3] < _box[3], (_box_keep, _box)
    $ assert abs(_box_keep[2] / float(_box_keep[3]) - 112.0 / 156.0) < 0.01, _box_keep

    click "冒险者名录"
    advance until screen "roster_screen"
    pause 0.3
    $ renpy.screenshot("_roster_overview.png")

    click "查看艾琳的详情"
    pause 0.3
    $ renpy.screenshot("_roster_detail.png")

    # 圣物槽位筛选 -> 选一件传说圣物 -> 看差值 -> 确认更换
    $ _sage_uid = dev_grant_equip("rl_sage_stone")
    $ assert len(roster_inventory()) == 5, roster_inventory()
    $ assert "rl_sage_stone" in [v["item"] for v in roster_inventory()], roster_inventory()
    click "筛选 圣物魔导器"
    pause 0.3
    click "选择装备 贤者之石残片"
    pause 0.3
    $ assert roster_delta("elin", _sage_uid)["mp"] > 0, roster_delta("elin", _sage_uid)
    $ _mp_before = roster_stats("elin")["total"]["mp"]
    $ renpy.screenshot("_roster_compare.png")
    click "确认更换装备"
    pause 0.3
    $ assert roster_item("elin", "relic")["item"] == "rl_sage_stone"
    $ assert roster_stats("elin")["total"]["mp"] == _mp_before + 20
    $ renpy.screenshot("_roster_equipped.png")

    # 被换下来的初始圣物不能凭空消失：实例还在、只是没穿，仓库里仍能选到
    $ _old_relic = "def_elin_relic"
    $ assert equip_find(_old_relic), "换下的初始圣物实例丢了"
    $ assert not equip_is_equipped("elin", _old_relic)
    $ assert _old_relic in [v["uid"] for v in roster_inventory("relic")], roster_inventory("relic")

    # 羁绊子页与恢复默认配装
    click "特殊互动与特性"
    pause 0.3
    $ renpy.screenshot("_roster_bond.png")

    click "恢复默认配装"
    pause 0.2
    $ assert roster_item("elin", "relic")["item"] == "rl_aroma_censer"
    click "返回角色总览"
    pause 0.2
    click "关闭名录"
    advance until screen "village_screen"


testcase flow_yukino:
    # 雪之下雪乃：村口相遇 → 接受「5 瓶治疗药水」的条件 → 交付入队 → 奖励关
    $ renpy.full_restart()
    $ _test.transition_timeout = 0.05
    $ _test.timeout = 90
    click "开始游戏"
    advance until screen "village_screen"

    # ---- 角色表注册：立绘自动绑定、助战与技能齐备、开局不在队里 ----
    $ assert char_exists("yukino"), "角色没注册上"
    $ assert renpy.has_image("char_yukino") and renpy.has_image("char_yukino_smile")
    $ assert roster_avatar("yukino") == "characters/yukino/images/avatar.png", roster_avatar("yukino")
    $ assert char_image("yukino", "portrait") == "characters/yukino/images/char_yukino_normal.png"
    $ assert not npc_db["yukino"].is_recruited
    $ assert "yukino" not in recruited_npcs, recruited_npcs
    $ assert len(char_nb_skills("yukino")) == 3, char_nb_skills("yukino")
    $ assert char_nb_special("yukino")["name"] == "绝对零度·断罪", char_nb_special("yukino")
    $ assert len(char_h_skills("yukino")) == 3, char_h_skills("yukino")

    # ---- 村口三个人并排：自动均分站位，立绘缩到 0.46 ----
    click "前往 村中心广场"
    advance until screen "village_screen"
    click "前往 村口"
    advance until screen "village_screen"
    $ assert sorted(n["id"] for n in NPC_PLACEMENT["gate"]) == ["smith", "villager", "yukino"], NPC_PLACEMENT["gate"]
    $ _lane = village_layout("gate")
    $ assert len(_lane) == 3 and round(_lane[2][1] - _lane[0][1], 2) == 0.52, _lane
    $ assert _lane[0][2] == 0.46, _lane
    pause 0.3
    $ renpy.screenshot("_gate_three.png")

    # ---- 第一次说话：她把条件写在笔记上，任务接取但不入队 ----
    click "和雪之下雪乃说话"
    advance until screen "choice"
    $ renpy.screenshot("_yukino_meet.png")
    click "「凭什么听你的。」"
    advance until screen "village_screen"
    $ assert quest_is_active("q_join_yukino"), quest_states
    $ assert not npc_db["yukino"].is_recruited, "接了任务就入队了"

    # ---- 任务日志里能看到这条入队条件 ----
    click "任务"
    advance until screen "quest_log_screen"
    pause 0.3
    $ renpy.screenshot("_yukino_quest.png")
    $ assert quest_state_tag("q_join_yukino") == "进行中", quest_state_tag("q_join_yukino")
    click "关闭"
    advance until screen "village_screen"

    # ---- 药水不够：她不松口 ----
    click "和雪之下雪乃说话"
    advance until screen "village_screen"
    $ assert not npc_db["yukino"].is_recruited
    $ assert npc_quest_marker("yukino") == "busy", npc_quest_marker("yukino")

    # ---- 凑齐 5 瓶：交付才入队，且药水真的被收走 ----
    $ inventory["potion"] = 6
    $ renpy.restart_interaction()
    pause 0.2
    click "和雪之下雪乃说话"
    advance until screen "choice"
    $ renpy.screenshot("_yukino_offer.png")
    click "把五瓶药水递过去"
    advance until screen "village_screen"
    $ assert npc_db["yukino"].is_recruited, "交付了药水却没入队"
    $ assert "yukino" in recruited_npcs, recruited_npcs
    $ assert inventory.get("potion", 0) == 1, inventory
    $ assert quest_is_done("q_join_yukino"), quest_states
    $ assert roster_item("yukino", "weapon")["item"] == "wp_mithril_sword", roster_item("yukino", "weapon")
    $ assert len([i for i in equipment_bag if i["uid"].startswith("def_yukino")]) == 4, equipment_bag
    $ renpy.screenshot("_yukino_joined.png")

    # ---- 名录：两张卡，雪之下已入队且四件初始配装都穿着 ----
    click "冒险者名录"
    advance until screen "roster_screen"
    pause 0.3
    $ renpy.screenshot("_roster_two.png")
    $ assert roster_recruited("yukino")
    $ assert all(roster_item("yukino", _s) for _s, _l in ROSTER_SLOTS), [roster_item("yukino", _s) for _s, _l in ROSTER_SLOTS]
    click "查看雪之下雪乃的详情"
    pause 0.3
    $ renpy.screenshot("_roster_yukino.png")
    $ assert roster_charm("yukino") == 0, roster_charm("yukino")
    click "特殊互动与特性"
    pause 0.3
    $ renpy.screenshot("_roster_yukino_bond.png")
    $ assert len(char_roster("yukino")["bond_traits"]) == 2, char_roster("yukino")["bond_traits"]
    click "返回角色总览"
    pause 0.2
    click "关闭名录"
    advance until screen "village_screen"

    # ---- 奖励关：胜负不改队伍，只推进奖励关进度 ----
    click "和雪之下雪乃说话"
    advance until screen "choice"
    click "「陪我练一场。」（奖励关）"
    advance until screen "hb_battle_screen"
    pause 0.5
    $ renpy.screenshot("_yukino_battle.png")
    $ hb_npc.h_pleasure = 96.0
    click "揉胸挑逗"
    pause 0.2
    $ assert hb_result == "win", hb_result
    pause 0.3
    $ renpy.screenshot("_yukino_win.png")
    click "结束"
    advance until screen "village_screen"
    $ assert hb_charm == 1, hb_charm
    $ assert npc_db["yukino"].is_recruited and "yukino" in recruited_npcs
    $ assert len([i for i in equipment_bag if i["item"] == "wp_mithril_sword"]) == 1, equipment_bag

    # ---- 装备来源自检：她身上的四件都必须是 equipment.json 里有的 ----
    $ assert equip_audit() == [], equip_audit()


testcase flow_equipment:
    $ renpy.full_restart()
    $ _test.transition_timeout = 0.05
    $ _test.timeout = 25
    click "开始游戏"
    advance until screen "village_screen"

    # ---- 主数据来自 data/equipment.json，但只含装备 item（槽位/属性/权重/品级是代码里的固定规则）----
    $ assert len(EQUIPMENT_DB) == 16, len(EQUIPMENT_DB)
    $ assert EQUIP_QUALITY_ORDER == ["N", "R", "SR", "SSR"], EQUIP_QUALITY_ORDER
    $ assert len(ROSTER_SLOTS) == 4 and len(ROSTER_STATS) == 7
    $ assert sorted(_EQUIP_DATA.keys()) == ["items", "note", "version"], list(_EQUIP_DATA.keys())

    # ---- 怪物图鉴来自 data/monsters.json，掉落物 id 跟着怪物走 ----
    $ assert len(MONSTER_DB) == 2, len(MONSTER_DB)
    $ assert [m["name"] for m in NB_ENEMY_TABLE["forest"]] == ["森林史莱姆", "暗影狼"], NB_ENEMY_TABLE["forest"]
    $ assert NB_ENEMY_DROP["森林史莱姆"] == [("slime_gel", 0.7), ("herb", 0.3), ("potion", 0.1), ("wild_lavender", 0.18)], NB_ENEMY_DROP["森林史莱姆"]
    $ assert NB_ENEMY_DROP["暗影狼"][-1] == ("beeswax_oil", 0.15), NB_ENEMY_DROP["暗影狼"]
    $ assert MONSTER_BY_NAME["暗影狼"]["drops"]["materials"][0]["id"] == "wolf_fang"
    $ assert EQUIP_DROP_POOLS["暗影狼"] == MONSTER_BY_NAME["暗影狼"]["drops"]["equipment"]
    $ assert MONSTER_BY_NAME["暗影狼"]["sprite_battle"] == "images/char/battle_wolf.png"
    # 没配 drops 的临时敌人回落到 default_drops
    $ assert monster_equipment_pool("练手木桩")["chance"] == 0.12, monster_equipment_pool("练手木桩")

    # ---- 素材掉落同样读怪物 JSON：概率 1 必掉 ----
    $ _mat_backup = list(NB_ENEMY_DROP["森林史莱姆"])
    $ NB_ENEMY_DROP["森林史莱姆"] = [("potion", 1.0)]
    $ _mats = nb_roll_drops([nb_Enemy("森林史莱姆", 90, 16, 6, 55, 22, "char_slime")])
    $ assert _mats == {"potion": 1}, _mats
    $ NB_ENEMY_DROP["森林史莱姆"] = _mat_backup

    # ---- 品级纯倍率：N×1.0 / R×1.25 / SR×1.6 / SSR×2.1，按设计档位等比换算 ----
    $ assert equip_instance_stats("wp_valkyrie_spear", "SSR")["atk"] == 48, equip_instance_stats("wp_valkyrie_spear", "SSR")
    $ assert equip_instance_stats("wp_valkyrie_spear", "N")["atk"] == int(round(48 * 1.0 / 2.1))
    $ assert equip_instance_stats("wp_herb_staff", "R")["atk"] == 18
    $ assert equip_instance_stats("wp_herb_staff", "SR")["atk"] == int(round(18 * 1.6 / 1.25))

    # ---- 掉落：概率 1 必掉、品级按权重指定 ----
    $ _pool_backup = dict(EQUIP_DROP_POOLS.get("森林史莱姆") or {})
    $ EQUIP_DROP_POOLS["森林史莱姆"] = dict(chance=1.0, items=["wp_valkyrie_spear"], weights={"SSR": 100})
    $ _foe = nb_Enemy("森林史莱姆", 90, 16, 6, 55, 22, "char_slime")
    $ _bag_before = len(equipment_bag)
    $ _dropped = equip_roll_battle_drops([_foe])
    $ assert len(_dropped) == 1, _dropped
    $ assert _dropped[0]["quality"] == "SSR", _dropped[0]
    $ assert len(equipment_bag) == _bag_before + 1, equipment_bag

    # ---- 概率 0 时不掉 ----
    $ EQUIP_DROP_POOLS["森林史莱姆"] = dict(chance=0.0, items=["wp_valkyrie_spear"])
    $ assert not equip_roll_battle_drops([_foe]), "概率 0 还掉了装备"
    $ EQUIP_DROP_POOLS["森林史莱姆"] = _pool_backup

    # ---- 掉落播报是合法富文本（颜色标签能被解析）----
    $ _dt = "装备战利品：" + equip_drop_label("wp_valkyrie_spear", "SSR") + "。"
    $ assert renpy.render(Text(_dt), 1200, 200, 0, 0).width > 0, _dt

    # ---- 装备加成真的进战斗面板 ----
    $ dev_recruit("elin")
    $ nb_sync_ally(npc_db["elin"])
    $ _hp0 = npc_db["elin"].bt_max_hp
    $ _atk0 = npc_db["elin"].bt_atk
    $ roster_equip_item("elin", _dropped[0]["uid"])
    $ nb_sync_ally(npc_db["elin"])
    $ assert npc_db["elin"].bt_atk > _atk0, (npc_db["elin"].bt_atk, _atk0)
    $ assert npc_db["elin"].bt_max_hp > _hp0, (npc_db["elin"].bt_max_hp, _hp0)

    # ---- 装备只能来自 equipment.json：JSON 里没有的 id 一律造不出来 ----
    $ assert equip_exists("wp_herb_staff") and not equip_exists("wp_ghost_blade")
    $ _n0 = len(equipment_bag)
    $ assert equip_new_instance("wp_ghost_blade") is None, "凭空造出了装备实例"
    $ assert equip_drop_add("wp_ghost_blade", "SSR") is None
    $ assert len(equipment_bag) == _n0, equipment_bag

    # 角色默认配装写错 id：槽位留空，连实例都不生成
    $ CHARACTERS["_ghost"] = dict(id="_ghost", name="幽灵", roster=dict(order=99, default_equip=dict(weapon="wp_ghost_blade")))
    $ assert _equip_default_uid("_ghost", "weapon") is None, "为不存在的装备生成了实例"
    $ assert equip_find("def__ghost_weapon") is None, equipment_bag
    $ CHARACTERS.pop("_ghost")

    # 怪物掉落池混进无效 id：掷点跳过、结算不播报、仓库不多东西
    $ _bad_pool = dict(EQUIP_DROP_POOLS["森林史莱姆"])
    $ EQUIP_DROP_POOLS["森林史莱姆"] = dict(chance=1.0, items=["wp_ghost_blade"], weights={"SSR": 100})
    $ assert not equip_roll_battle_drops([_foe]), "无效掉落池还掉了装备"
    $ EQUIP_DROP_POOLS["森林史莱姆"] = _bad_pool

    # 数据自检：角色配装、怪物掉落池、存档实例全部指向真实存在的装备
    $ assert equip_audit() == [], equip_audit()
    $ assert equip_audit_problems == [], equip_audit_problems

    # 自检本身要能查出问题：故意往默认掉落池塞一个无效 id
    $ _dp = EQUIP_DROP_POOLS["__default__"]
    $ _dp_items = list(_dp["items"])
    $ _dp["items"] = _dp_items + ["wp_ghost_blade"]
    $ assert equip_audit(include_runtime=False), "自检没报出无效的掉落 id"
    $ _dp["items"] = _dp_items
    $ assert equip_audit(include_runtime=False) == []

    # ---- 界面：仓库里能看到品级标签与实例 ----
    click "冒险者名录"
    advance until screen "roster_screen"
    pause 0.3
    click "查看艾琳的详情"
    pause 0.3
    $ renpy.screenshot("_equip_detail.png")
    click "筛选 主手武器"
    pause 0.3
    $ renpy.screenshot("_equip_bag.png")
    click "关闭名录"
    advance until screen "village_screen"


testcase flow_bag:
    $ renpy.full_restart()
    $ _test.transition_timeout = 0.05
    $ _test.timeout = 30
    click "开始游戏"
    advance until screen "village_screen"

    # ---- 开局行囊：一瓶药水 + 艾琳的 4 件初始配装（都在身上，标「装备中」）----
    $ assert bag_count() == 5, [(r["name"], r["kind"]) for r in bag_entries()]
    $ assert bag_entries()[0]["name"] == "治疗药水", bag_entries()
    $ assert len(bag_filter("equipment")) == 4, bag_filter("equipment")
    $ assert all(r["worn_by"] == "elin" for r in bag_filter("equipment")), bag_filter("equipment")

    # ---- 道具图鉴来自 data/items.json，item_info 是它的兼容层 ----
    $ assert len(ITEM_DB) == 7, len(ITEM_DB)
    $ assert sorted(_ITEM_DATA.keys()) == ["items", "note", "version"], list(_ITEM_DATA.keys())
    $ assert item_info["potion"][0] == "治疗药水"
    $ assert item_info["herb"] == ("林间草药", ITEM_BY_ID["herb"]["desc"])
    $ assert ITEM_BY_ID["beeswax_oil"]["giftable"] and ITEM_BY_ID["beeswax_oil"]["affection"] == 20

    # ---- 分类 / 搜索 / 排序 ----
    $ inventory["herb"] = 3
    $ inventory["slime_gel"] = 2
    $ inventory["wild_lavender"] = 1
    $ _bag_uid = dev_grant_equip("wp_valkyrie_spear", "SSR")
    $ assert bag_count() == 9, bag_count()
    $ assert len(bag_filter("material")) == 3, bag_filter("material")
    $ assert len(bag_filter("consumable")) == 1
    $ assert len(bag_filter("equipment")) == 5, bag_filter("equipment")
    $ assert "苍穹誓约圣枪" in [r["name"] for r in bag_filter("equipment")], bag_filter("equipment")
    $ assert [r["name"] for r in bag_filter("all", "治疗", "default")] == ["治疗药水"], bag_filter("all", "治疗")
    $ assert bag_filter("all", "", "qty")[0]["name"] == "林间草药", bag_filter("all", "", "qty")
    $ assert bag_filter("all", "", "rarity")[0]["rarity"] == "SSR"

    # ---- 界面：一屏双栏 ----
    click "背包"
    advance until screen "bag_screen"
    pause 0.4
    $ renpy.screenshot("_bag_all.png")

    # 初始配装的详情：来源标注为「初始配装」，卸下后依然在这里
    click "查看 月光草木杖"
    pause 0.3
    $ renpy.screenshot("_bag_initial_detail.png")
    $ assert bag_entry_get("e:def_elin_weapon")["bound"], bag_entry_get("e:def_elin_weapon")

    click "分类 消耗品"
    pause 0.3
    click "查看 治疗药水"
    pause 0.3
    $ renpy.screenshot("_bag_potion.png")

    # ---- 使用道具：对同伴生效并扣掉一瓶 ----
    $ nb_sync_ally(npc_db["elin"])
    $ npc_db["elin"].bt_hp = 1
    click "使用道具"
    pause 0.3
    click "目标 艾琳"
    pause 0.3
    $ assert npc_db["elin"].bt_hp == 51, npc_db["elin"].bt_hp
    $ assert "potion" not in inventory, inventory
    $ assert bag_msg.startswith("对 艾琳"), bag_msg

    # ---- 赠予材料：加好感、扣库存 ----
    click "分类 材料"
    pause 0.3
    click "查看 野生薰衣草束"
    pause 0.3
    $ _aff0 = npc_db["elin"].affection
    click "赠予角色"
    pause 0.3
    click "目标 艾琳"
    pause 0.3
    $ assert npc_db["elin"].affection == min(100, _aff0 + 15), (npc_db["elin"].affection, _aff0)
    $ assert "wild_lavender" not in inventory, inventory

    # ---- 装备：从行囊穿上 / 卸下 ----
    click "分类 装备"
    pause 0.3
    click "查看 苍穹誓约圣枪"
    pause 0.3
    $ renpy.screenshot("_bag_equip_detail.png")
    click "穿戴 / 更换"
    pause 0.3
    click "目标 艾琳"
    pause 0.3
    $ assert roster_item("elin", "weapon")["item"] == "wp_valkyrie_spear", roster_item("elin", "weapon")
    $ assert bag_entry_get("e:" + _bag_uid)["worn_by"] == "elin"
    $ renpy.screenshot("_bag_equipped.png")

    # ---- 搜索框：词写入后列表跟着过滤 ----
    $ bag_query = "圣枪"
    $ renpy.restart_interaction()
    pause 0.3
    $ renpy.screenshot("_bag_search.png")
    $ assert len(bag_filter("all", bag_query, "default")) == 1, bag_filter("all", bag_query, "default")
    $ bag_query = ""
    $ renpy.restart_interaction()
    pause 0.3

    click "卸下装备"
    pause 0.3
    $ assert roster_item("elin", "weapon") is None, roster_item("elin", "weapon")
    $ renpy.screenshot("_bag_after_unequip.png")
    $ assert bag_msg == "已从 艾琳 身上卸下「苍穹誓约圣枪」", bag_msg

    # ---- 初始配装同样不能「卸下就没了」：直接在名录里卸甲，实例必须还在 ----
    $ roster_unequip("elin", "armor")
    $ assert equip_find("def_elin_armor"), "卸下的初始防具实例丢了"
    $ assert not equip_is_equipped("elin", "def_elin_armor")
    $ assert bag_entry_get("e:def_elin_armor") is not None, bag_entries()
    $ assert bag_entry_get("e:def_elin_armor")["worn_by"] is None
    $ assert "def_elin_armor" in [v["uid"] for v in roster_inventory("armor")], roster_inventory("armor")
    $ roster_reset("elin")
    $ assert equip_is_equipped("elin", "def_elin_armor"), "恢复默认配装没穿回去"

    click "关闭"
    advance until screen "village_screen"


init python:
    def dev_make_test_allies():
        """测试专用：临时登记 3 名假同伴，用来验证多人出战流程。
        他们同样走角色表（立绘 / 技能 / S技），但不进冒险者名录，正式流程里不会出现。"""
        specs = [
            ("kain", "凯恩", "images/char/kain_back.png", "烈焰斩", 15, 1.7, "红莲剑舞"),
            ("lilith", "莉莉丝", "images/char/lilith_back.png", "暗影箭", 16, 1.8, "虚空湮灭炮"),
            ("mia", "米娅", "images/char/mia_back.png", "圣盾猛击", 14, 1.6, "圣光裁决"),
        ]
        for cid, nm, sprite, sk_name, cost, power, sp_name in specs:
            if not char_exists(cid):
                register_character(dict(
                    id=cid, name=nm, role="companion",
                    normal_battle=dict(
                        back_sprite=sprite,
                        assist_skill=dict(name=sk_name, power=20),
                        skills=[dict(id=sk_name, name=sk_name, cost=cost, kind="attack", power=power)],
                        special=dict(id=sp_name, name=sp_name, cp=100, power=2.6),
                    ),
                ))
            if cid not in npc_db:
                npc_db[cid] = SpecialNPC(cid, nm, sk_name, 20)


init python:
    def dev_grant_equip(iid, quality=None):
        """测试专用：直接往仓库塞一件装备，返回实例 uid。
        同样只认 equipment.json 里登记过的 id —— 未登记就返回 None，不造东西。"""
        inst = equip_new_instance(iid, quality)
        return inst["uid"] if inst else None


testcase flow_audit:
    # 五类数据来源自检必须全空：技能 / 装备 / 等级面板 / 立绘 / 道具
    $ renpy.full_restart()
    $ _test.transition_timeout = 0.05
    $ _test.timeout = 25
    click "开始游戏"
    advance until screen "village_screen"
    $ assert not store.skill_audit_problems, store.skill_audit_problems
    $ assert not store.equip_audit_problems, store.equip_audit_problems
    $ assert not store.roster_audit_problems, store.roster_audit_problems
    $ assert not store.char_art_problems, store.char_art_problems
    $ assert not store.item_audit_problems, store.item_audit_problems
    $ assert not store.stat_audit_problems, store.stat_audit_problems
    # 等级只有一个来源：同伴跟主角同级，角色表里没有第二份 level
    $ assert roster_level("elin") == player.level, (roster_level("elin"), player.level)
    $ assert roster_level("yukino") == player.level, (roster_level("yukino"), player.level)
    $ assert "level" not in roster_conf("elin") and "level" not in roster_conf("yukino"), roster_conf("elin")
    # 技能只能来自 skills.json
    $ assert nb_skill("sk_herb_throw")["name"] == "草药投掷"
    $ assert hb_skill_def("hb_cowgirl_ride")["is_mutual"]
    $ assert [s["id"] for s in char_h_skills("yukino")] == ["hb_private_tease", "hb_oral_service", "hb_cowgirl_ride"]
    # 面板数值只有一个来源：名录七项 == ally_total，战斗四项 == ally_panel
    $ assert roster_stats("elin")["total"] == ally_total("elin"), roster_stats("elin")["total"]
    $ assert nb_ally_panel(npc_db["elin"]) == ally_panel("elin"), nb_ally_panel(npc_db["elin"])
    $ assert ally_panel("elin")["hp"] == ally_base("elin")["hp"] + equip_bonus("elin")["hp"]
    $ assert item_value("potion", "hp") == 50, item_value("potion", "hp")


init python:
    def dev_recruit(npc_id):
        """测试专用：直接让它入队（正式流程走对话 roster_join）"""
        if not npc_db[npc_id].is_recruited:
            roster_join(npc_id)
        elif npc_id not in recruited_npcs and len(recruited_npcs) < 4:
            recruited_npcs.append(npc_id)
        renpy.restart_interaction()
