# dev_selftest.rpy —— 战斗逻辑自检（开发期回归用，不参与正式游戏流程）
#
# 直接在 init python 里对战斗逻辑做无界面模拟，把结果写进 zz_selftest.txt。
# 运行方式：renpy.exe . test dev_selftest   （报告写到 docs/dev_selftest.txt）

init python:

    def _zz_log(msg):
        pass

    def zz_selftest():
        global recruited_npcs, inventory, nb_enemies, nb_party, nb_phase
        global nb_selected_idx, nb_target_index, nb_round_done, nb_log, nb_defending

        results = []

        # 测试用的假同伴（同样走角色表，正式流程不会出现）
        dev_make_test_allies()

        def check(name, cond, detail=""):
            results.append((bool(cond), name, detail))

        def one_enemy(atk=100, hp=9999):
            """把场上敌人统一成一只固定木桩，方便做数值对比"""
            global nb_enemies
            nb_enemies[:] = [nb_Enemy("测试木桩", hp, atk, 0, 0, 0, "char_slime", 1,
                                      "images/char/battle_slime.png", 1)]

        def sim(dmg_mode):
            """单人队伍打一只木桩，返回损失 HP"""
            nb_prepare("forest")
            one_enemy(100)
            npc = nb_party[0]
            npc.bt_hp = npc.bt_max_hp
            random.seed(7)
            nb_select_ally(0)
            if dmg_mode == "shield":
                nb_player_action(("skill", 2))      # 艾琳 星辉庇护
            else:
                nb_player_action("attack")
            return npc.bt_max_hp - npc.bt_hp

        # ---------- T1 四人队伍普攻清场 → 胜利 ----------
        recruited_npcs = ["elin", "kain", "lilith", "mia"]
        nb_prepare("forest")
        one_enemy(5, 1)
        guard = 0
        while nb_phase == "player" and guard < 40:
            guard += 1
            acted = False
            for i in range(len(nb_party)):
                if nb_phase != "player":
                    break
                if nb_party[i].bt_hp <= 0 or nb_party[i].id in nb_round_done:
                    continue
                nb_select_ally(i)
                if nb_selected_idx == i:
                    nb_player_action("attack")
                    acted = True
            if not acted:
                break
        check("T1 四人普攻清场", nb_phase == "victory",
              "phase=%s 循环=%d" % (nb_phase, guard))
        check("T1 敌人全部倒下", all(e.hp <= 0 for e in nb_enemies),
              str([e.hp for e in nb_enemies]))
        check("T1 队伍仍有余力", any(n.bt_hp > 0 for n in nb_party), "")

        # ---------- T2 护盾减伤 ----------
        recruited_npcs = ["elin"]
        base_dmg = sim("attack")
        shield_dmg = sim("shield")
        check("T2 护盾确实减伤", shield_dmg * 2 <= base_dmg + 1,
              "普通=%d 护盾=%d" % (base_dmg, shield_dmg))
        check("T2 无护盾时敌人确实造成伤害", base_dmg > 0, "普通=%d" % base_dmg)

        # ---------- T3 满血喝药水不浪费 ----------
        nb_prepare("forest")
        one_enemy(1)
        inventory["potion"] = 2
        npc = nb_party[0]
        npc.bt_hp = npc.bt_max_hp
        nb_select_ally(0)
        nb_player_action("potion")
        check("T3 满血喝药水不消耗", inventory.get("potion", 0) == 2,
              "剩余=%d 日志=%s" % (inventory.get("potion", 0), nb_log))
        npc.bt_hp = 10
        nb_selected_idx = None
        nb_select_ally(0)
        nb_player_action("potion")
        check("T3 残血喝药水生效", inventory.get("potion", 0) == 1 and npc.bt_hp > 10,
              "HP=%d 剩余=%d" % (npc.bt_hp, inventory.get("potion", 0)))

        # ---------- T4 MP 不足不能用技能 ----------
        nb_prepare("forest")
        one_enemy(1)
        npc = nb_party[0]
        npc.bt_mp = 0
        nb_select_ally(0)
        before = list(nb_round_done)
        nb_player_action(("skill", 0))
        check("T4 MP 不足拒绝施法且不结束回合",
              nb_phase == "player" and nb_round_done == before and npc.bt_mp == 0,
              "phase=%s 日志=%s" % (nb_phase, nb_log))

        # ---------- T5 逃跑 ----------
        nb_prepare("forest")
        one_enemy(1)
        nb_select_ally(0)
        nb_player_action("flee")
        check("T5 逃跑结束战斗", nb_phase == "flee", "phase=%s" % nb_phase)

        # ---------- T6 倒下的同伴不能行动 ----------
        recruited_npcs = ["elin", "kain"]
        nb_prepare("forest")
        one_enemy(1)
        nb_party[1].bt_hp = 0
        nb_selected_idx = None
        nb_select_ally(1)
        check("T6 倒下同伴不可选中",
              nb_selected_idx is None and "力竭" in nb_log,
              "sel=%s 日志=%s" % (nb_selected_idx, nb_log))

        # ---------- T7 目标倒下后自动顺延 ----------
        recruited_npcs = ["elin"]
        nb_prepare("forest")
        nb_enemies[:] = [
            nb_Enemy("木桩A", 50, 10, 0, 10, 5, "a", 1, "images/char/battle_slime.png", 0),
            nb_Enemy("木桩B", 50, 10, 0, 10, 5, "b", 1, "images/char/battle_wolf.png", 1),
        ]
        nb_target_index = 0
        nb_enemies[0].hp = 0
        tgt = nb_current_target()
        check("T7 目标倒下自动切换", tgt is not None and tgt.name == "木桩B" and nb_target_index == 1,
              "target=%s idx=%s" % (getattr(tgt, "name", None), nb_target_index))

        # ---------- T8 旧存档同伴自动补全战斗字段 ----------
        fresh = SpecialNPC("mia", "米娅", "圣盾猛击", 20)
        nb_sync_ally(fresh)
        check("T8 旧存档补全 bt_ 字段",
              all(hasattr(fresh, a) for a in
                  ("bt_hp", "bt_max_hp", "bt_mp", "bt_max_mp", "bt_atk", "bt_def", "bt_cp")),
              "bt_hp=%s" % getattr(fresh, "bt_hp", None))

        # ---------- T9 全员倒下 = 战败 ----------
        recruited_npcs = ["elin"]
        nb_prepare("forest")
        one_enemy(999)
        npc = nb_party[0]
        npc.bt_hp = 1
        nb_select_ally(0)
        nb_player_action("attack")
        check("T9 全员倒下判定战败", nb_phase == "defeat", "phase=%s 日志=%s" % (nb_phase, nb_log))

        # ---------- T10 全员力竭进场不卡死 ----------
        recruited_npcs = ["elin"]
        npc.bt_hp = 0
        nb_prepare("forest")
        check("T10 全员力竭进场自动站起", any(n.bt_hp > 0 for n in nb_party),
              "hp=%s" % [n.bt_hp for n in nb_party])

        # ---------- T11 胜利结算数值 ----------
        nb_prepare("forest")
        exp_sum = sum(e.exp_reward for e in nb_enemies)
        gold_sum = sum(e.gold_reward for e in nb_enemies)
        check("T11 敌人奖励为正", exp_sum > 0 and gold_sum > 0, "exp=%d gold=%d" % (exp_sum, gold_sum))

        # ---------- T12 CP 攒满才能放 S 技 ----------
        # 队伍留一个还没行动的同伴，避免 S 技之后立刻被敌人反击加了 CP，干扰断言
        recruited_npcs = ["elin", "kain"]
        nb_prepare("forest")
        one_enemy(99999)
        for n in nb_party:
            n.bt_hp = n.bt_max_hp          # 前面 T6 把凯恩打成过残血，这里复位
        npc = nb_party[0]
        npc.bt_cp = 0
        nb_selected_idx = None
        nb_select_ally(0)
        nb_player_action("special")          # CP 不足，应被拒绝
        refused = (npc.bt_cp == 0)
        npc.bt_cp = 100
        foe = nb_current_target()
        hp_before = foe.hp
        nb_selected_idx = None
        nb_select_ally(0)
        nb_player_action("special")
        check("T12 CP 不足不能放 S 技", refused, "cp=%d" % npc.bt_cp)
        check("T12 S 技消耗全部 CP 并造成重击",
              npc.bt_cp == 0 and foe.hp < hp_before,
              "cp=%d dmg=%d" % (npc.bt_cp, hp_before - foe.hp))

        # ---------- T13 治疗技：满血拒绝、残血生效 ----------
        recruited_npcs = ["elin"]
        nb_prepare("forest")
        one_enemy(1)
        npc = nb_party[0]
        npc.bt_hp = npc.bt_max_hp
        npc.bt_mp = npc.bt_max_mp
        nb_selected_idx = None
        nb_select_ally(0)
        nb_player_action(("skill", 1))       # 星光治愈
        full_ok = (npc.bt_mp == npc.bt_max_mp)
        npc.bt_hp = 20
        mp_before = npc.bt_mp
        nb_selected_idx = None
        nb_select_ally(0)
        nb_player_action(("skill", 1))
        check("T13 满血不浪费治疗技", full_ok, "MP=%d" % npc.bt_mp)
        check("T13 残血治疗生效并扣 MP",
              npc.bt_hp > 20 and npc.bt_mp == mp_before - 18,
              "HP=%d MP=%d" % (npc.bt_hp, npc.bt_mp))

        # ---------- T14 状态页数据源 ----------
        recruited_npcs = ["elin", "kain", "lilith", "mia"]
        rows = village_party_detail()
        check("T14 状态页列出四名同伴", len(rows) == 4,
              "rows=%d" % len(rows))
        check("T14 每行带技能文本", all(r[1] for r in rows), str([r[1][:10] for r in rows]))

        # ---------- 输出报告 ----------
        lines = []
        fails = 0
        for ok, name, detail in results:
            if not ok:
                fails += 1
            lines.append("%s  %s%s" % ("PASS" if ok else "FAIL", name,
                                       ("  |  " + detail) if detail else ""))
        lines.append("")
        lines.append("总计 %d 项，失败 %d 项" % (len(results), fails))
        report = "\n".join(lines)
        with open(os.path.join(config.basedir, "docs", "dev_selftest.txt"), "w", encoding="utf-8") as f:
            f.write(report)
        print(report)
        if fails:
            raise Exception("dev_selftest 失败 %d 项：\n%s" % (fails, report))


testcase dev_selftest:
    $ _test.timeout = 30
    $ zz_selftest()
