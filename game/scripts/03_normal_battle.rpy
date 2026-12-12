# 03_normal_battle.rpy —— 普通回合制战斗（逻辑 + UI，所有符号统一 nb_ 前缀）
#
# 核心设定：
#   · 普通战斗由「已收服的同伴」出战，主角不上场，队伍最多 4 人；
#   · 点击某位同伴的立绘 → 在她左侧展开竖排指令（普攻 / 技能 / S技 / 道具 / 逃跑），
#     点「技能」再向右展开二级技能表；
#   · 每人每回合行动一次，全队行动完敌人反击一次；
#   · 底部状态栏默认展开，右下角按钮或 Tab 键可随时收起 / 展开（HP / MP / CP）；
#   · 全员倒下 = 战斗失败。战后经验与金币归主角。
#
# 界面布局（按参考图）：
#   · 森林空地上 1~2 只敌人（立绘带呼吸浮动），头顶木框名匾（名字 + 红条），点击名匾切换攻击目标；
#   · 四名同伴的立绘并排站在画面底部，只露半身，脚部自然出屏；
#   · 指令菜单与技能表贴在左下，底部状态栏默认展开，右下角「▼ 隐藏状态栏」按钮。

init python:
    import random
    import time

    class nb_Enemy:
        """普通战斗敌人"""

        def __init__(self, name, hp, atk, def_, exp_reward, gold_reward, sprite, lv=1,
                     sprite_battle=None, pos=0):
            self.name = name
            self.lv = lv
            self.max_hp = hp
            self.hp = hp
            self.atk = atk
            self.def_ = def_
            self.exp_reward = exp_reward
            self.gold_reward = gold_reward
            self.sprite = sprite
            self.sprite_battle = sprite_battle or sprite
            self.pos = pos

    # 各区域的敌人图鉴：按 data/monsters.json 的 area 自动分桶，
    # lv 为建议挑战等级，数值随主角等级成长（改怪物只改 JSON）
    NB_ENEMY_TABLE = {}
    for _m in MONSTER_DB:
        NB_ENEMY_TABLE.setdefault(_m["area"], []).append(_m)

    # 敌人站位：按场上人数固定一套（近大远小的并排感），不会随画面「随手调」。
    # cx 是立绘中心 x，ypos/h 是立绘的顶边与高度，plate_y 是头顶牌匾的顶边。
    # 技能特效的落点就是这套站位算出来的 —— 换阵型，特效自动跟着走。
    NB_FORMATIONS = {
        # 1 只：站在中间偏右，比双人时略大一点，脚下同一地平线
        1: [dict(cx=1120, ypos=196, w=395, h=280, plate_y=76)],
        # 2 只：左小右大，尺寸沿用原来的立绘比例
        2: [dict(cx=900, ypos=290, w=262, h=186, plate_y=170),
            dict(cx=1420, ypos=226, w=350, h=250, plate_y=106)],
        # 3 只：并排三等分，左中右依次略大
        3: [dict(cx=720, ypos=306, w=240, h=170, plate_y=186),
            dict(cx=1080, ypos=276, w=282, h=200, plate_y=156),
            dict(cx=1440, ypos=246, w=324, h=230, plate_y=126)],
    }

    def nb_foe_slot(foe):
        """某只敌人当前该站哪儿（按这一场的敌人数量取阵型）"""
        slots = NB_FORMATIONS.get(len(nb_enemies)) or NB_FORMATIONS[2]
        idx = foe.pos if 0 <= foe.pos < len(slots) else 0
        return slots[idx]

    # 敌人牌匾：原图 680x193，按 320x91 显示；名字牌与血条槽的相对位置（按原图比例换算）
    NB_PLATE_W = 320
    NB_PLATE_H = 91
    NB_PLATE_NAME_CY = 25     # 名字牌中心 y（原图 53/193）
    # 血条槽：原图凹槽内沿 x 49~630、y 136~176 → 320x91 下 x23~297、y64~83
    # 整条槽高约 19px，血条就按槽内尺寸铺满（之前只铺了槽底那条窄缝，看着像多出一条）
    NB_PLATE_BAR_X = 23       # 凹槽左内沿
    NB_PLATE_BAR_Y = 64       # 凹槽上内沿
    NB_PLATE_BAR_W = 274      # 凹槽宽度
    NB_PLATE_BAR_H = 19

    # 同伴的等级成长系数：角色表 normal_battle 只写 1 级基准值，
    # 往上怎么长统一在这里给，避免每个角色各写一套曲线
    # 成长曲线只有一份：00_stats.rpy 的 ALLY_GROWTH（这里保留旧名给历史调用）
    NB_ALLY_GROWTH = ALLY_GROWTH

    # 敌人的素材掉落表：名字 -> [(道具 id, 概率), ...]，同样来自 data/monsters.json
    # （装备掉落走 monsters.json 的 drops.equipment，由 00_equipment.rpy 掷点）
    NB_ENEMY_DROP = dict((m["name"], monster_material_drops(m["name"])) for m in MONSTER_DB)

    def nb_roll_drops(enemies):
        """战斗胜利后按敌人种类掷素材，返回 {道具 id: 数量}"""
        got = {}
        for foe in enemies:
            for iid, chance in NB_ENEMY_DROP.get(foe.name, []):
                if random.random() < chance:
                    got[iid] = got.get(iid, 0) + 1
        for iid, cnt in got.items():
            inventory[iid] = inventory.get(iid, 0) + cnt
        return got

    def nb_damage(atk, scale, defense):
        """伤害公式（README 锁定）：max(1, 攻击力 * 倍率 - 防御)"""
        return max(1, int(atk * scale - defense))

    def nb_make_enemies(area):
        """按区域与主角等级生成 1~3 只敌人（阵型由人数决定）"""
        table = NB_ENEMY_TABLE.get(area, NB_ENEMY_TABLE["forest"])
        pool = [e for e in table if e["lv"] <= player.level + 1] or table[:1]

        roll = random.random()
        count = 3 if roll < 0.2 else (2 if roll < 0.65 else 1)
        count = min(count, len(pool))
        picks = random.sample(pool, count)

        foes = []
        for idx, base in enumerate(picks):
            gap = max(0, player.level - base["lv"])
            scale = 1 + 0.18 * gap
            foes.append(nb_Enemy(
                base["name"],
                int(base["hp"] * scale),
                int(base["atk"] + 2 * gap),
                base["def_"] + gap,
                int(base["exp"] * scale),
                int(base["gold"] * scale),
                base["sprite"],
                lv=base["lv"] + gap,
                sprite_battle=base.get("sprite_battle"),
                pos=idx,
            ))
        return foes

    # ---------------- 同伴战斗面板 ----------------

    def nb_ally_base(cid, level):
        """同伴面板基准（1 级数值 + 等级成长，不含装备）—— 转调数值总入口"""
        return ally_base(cid, level)

    def nb_equip_bonus(cid):
        """同伴当前配装的属性加成 —— 转调数值总入口"""
        return equip_bonus(cid)

    def nb_ally_panel(npc):
        """同伴战斗面板（含装备，换装后下一场立刻生效）—— 转调数值总入口"""
        return ally_panel(npc.id)

    def nb_sync_ally(npc):
        """补全并同步同伴的战斗属性（等级成长 + 装备加成，兼容旧存档）"""
        panel = nb_ally_panel(npc)

        if not hasattr(npc, "bt_max_hp"):
            npc.bt_max_hp = panel["hp"]
            npc.bt_hp = panel["hp"]
            npc.bt_max_mp = panel["mp"]
            npc.bt_mp = panel["mp"]
            npc.bt_cp = 50
            npc.bt_max_cp = 100
        else:
            # CP（S技槽）缺失时补上，兼容老存档
            if not hasattr(npc, "bt_cp"):
                npc.bt_cp = 50
                npc.bt_max_cp = 100
            # 上限提高时补差值（不回满）；换下装备时按新上限向下压，不留虚高血量
            if panel["hp"] > npc.bt_max_hp:
                npc.bt_hp += panel["hp"] - npc.bt_max_hp
            npc.bt_hp = min(npc.bt_hp, panel["hp"])
            npc.bt_max_hp = panel["hp"]
            if panel["mp"] > npc.bt_max_mp:
                npc.bt_mp += panel["mp"] - npc.bt_max_mp
            npc.bt_mp = min(npc.bt_mp, panel["mp"])
            npc.bt_max_mp = panel["mp"]

        npc.bt_atk = panel["atk"]
        npc.bt_def = panel["def_"]
        npc.bt_level = player.level

    def nb_active_party():
        """当前出战队伍（最多 4 人），顺便补全战斗属性"""
        party = []
        for nid in recruited_npcs[:4]:
            if nid in npc_db:
                npc = npc_db[nid]
                nb_sync_ally(npc)
                party.append(npc)
        return party

    def nb_ally_sprite(npc):
        """出战立绘来自角色表（normal_battle.back_sprite / assets.back_sprite）"""
        if npc is None:
            return ""
        return char_nb_sprite(npc.id)

    def nb_ally_skills(npc):
        """同伴技能表来自角色表；没配技能的角色退回一条助战治疗"""
        if npc is None:
            return []
        skills = char_nb_skills(npc.id)
        if skills:
            return skills
        return [dict(id="assist", name=npc.assist_skill_name, cost=12,
                     kind="heal", heal=npc.assist_power * 2)]

    def nb_ally_special(npc):
        """S技：消耗 CP 的奥义，来自角色表；没配就给一记通用重击"""
        sp = char_nb_special(npc.id) if npc is not None else None
        return sp or dict(id="special", name="全力一击", cp=100, power=2.5)

    def nb_add_cp(npc, amount):
        """积攒 CP（上限 100）"""
        if npc is None:
            return
        npc.bt_cp = min(getattr(npc, "bt_max_cp", 100), getattr(npc, "bt_cp", 0) + amount)

    def nb_ally_full_restore():
        """睡觉：全队回满"""
        for npc in nb_active_party():
            npc.bt_hp = npc.bt_max_hp
            npc.bt_mp = npc.bt_max_mp
            npc.bt_cp = getattr(npc, "bt_max_cp", 100)

    def nb_ally_revive(ratio=0.4):
        """战败后把队伍扶起来，至少恢复到一定比例的 HP"""
        for npc in nb_active_party():
            npc.bt_hp = max(npc.bt_hp, max(1, int(npc.bt_max_hp * ratio)))
            npc.bt_mp = min(npc.bt_mp, npc.bt_max_mp)

    def nb_ally_status_lines():
        """状态页用：每名同伴的战斗面板与技能"""
        lines = []
        for npc in nb_active_party():
            lines.append("%s　Lv.%d　HP %d/%d　MP %d/%d　CP %d/%d　攻 %d 防 %d" % (
                npc.name, npc.bt_level, npc.bt_hp, npc.bt_max_hp,
                npc.bt_mp, npc.bt_max_mp, npc.bt_cp, npc.bt_max_cp,
                npc.bt_atk, npc.bt_def))
            for sk in nb_ally_skills(npc):
                lines.append("　　【%s】%d MP" % (sk["name"], sk["cost"]))
        return lines

    # ---------------- 战斗流程逻辑 ----------------

    def nb_prepare(area="forest"):
        global nb_enemies, nb_target_index, nb_party, nb_round_done
        global nb_turn, nb_log, nb_defending, nb_phase, nb_selected_idx
        global nb_busy, nb_wait, nb_pending_turn, nb_vfx_list

        nb_enemies = nb_make_enemies(area)
        nb_target_index = 0
        nb_party = nb_active_party()
        # 防御：旧存档里同伴可能全员力竭，至少让她们撑着上场，避免无指令可用的死锁
        if nb_party and not any(n.bt_hp > 0 for n in nb_party):
            for n in nb_party:
                n.bt_hp = max(1, int(n.bt_max_hp * 0.3))
            nb_forced_stand = True
        else:
            nb_forced_stand = False
        nb_round_done = []
        nb_turn = 1
        nb_defending = False
        nb_phase = "player"
        nb_selected_idx = None
        # 指令动画期间锁住输入；特效列表与等待时长每场重置
        nb_busy = False
        nb_wait = 0.0
        nb_pending_turn = False
        nb_clear_vfx()
        nb_log = ("遭遇了 %s。点击同伴立绘下达指令；点击敌人立绘或它的名牌可切换攻击目标。"
                  % "、".join(e.name for e in nb_enemies))
        if nb_forced_stand:
            nb_log = "同伴们带伤撑着站了起来。\n" + nb_log

    def nb_actor():
        """当前选中的同伴（未选择时为 None）"""
        if nb_party and nb_selected_idx is not None and 0 <= nb_selected_idx < len(nb_party):
            return nb_party[nb_selected_idx]
        return None

    def nb_select_ally(idx):
        """点击同伴立绘：选中 / 取消选中，并给出不能行动的原因"""
        global nb_selected_idx, nb_log
        if idx >= len(nb_party):
            return
        npc = nb_party[idx]
        if npc.bt_hp <= 0:
            nb_selected_idx = None
            nb_log = "%s 已经力竭，无法行动。" % npc.name
            return
        if npc.id in nb_round_done:
            nb_selected_idx = None
            nb_log = "%s 本回合已经行动过了。" % npc.name
            return
        nb_selected_idx = None if nb_selected_idx == idx else idx

    def nb_current_target():
        """当前攻击目标；目标倒下后自动顺延到下一只存活的敌人"""
        global nb_target_index
        if 0 <= nb_target_index < len(nb_enemies) and nb_enemies[nb_target_index].hp > 0:
            return nb_enemies[nb_target_index]
        for i, foe in enumerate(nb_enemies):
            if foe.hp > 0:
                nb_target_index = i
                return foe
        return None

    def nb_alive_enemies():
        return [e for e in nb_enemies if e.hp > 0]

    def nb_enemy_act():
        """敌人回合：所有存活敌人各扑向一名还站着的同伴"""
        global nb_phase, nb_log
        alive = [n for n in nb_party if n.bt_hp > 0]
        if not alive:
            nb_phase = "defeat"
            return ""

        lines = []
        for foe in nb_alive_enemies():
            target = random.choice(alive)
            dmg = max(1, int(foe.atk * random.uniform(0.9, 1.1) - target.bt_def))
            if nb_defending:
                dmg = max(1, int(dmg * 0.5))
            target.bt_hp = max(0, target.bt_hp - dmg)
            nb_add_cp(target, 15)

            if target.bt_hp <= 0:
                lines.append("%s 扑向 %s，造成 %d 点伤害——%s 倒下了。" % (
                    foe.name, target.name, dmg, target.name))
                alive = [n for n in nb_party if n.bt_hp > 0]
                if not alive:
                    nb_phase = "defeat"
                    return "\n".join(lines[-2:])
            else:
                lines.append("%s 扑向 %s，造成 %d 点伤害。" % (foe.name, target.name, dmg))

        return "\n".join(lines[-2:])

    def nb_end_actor_turn():
        """一名同伴行动结束：还有同伴能动就等玩家点立绘；全员动完则敌人反击"""
        global nb_round_done, nb_turn, nb_defending, nb_selected_idx, nb_log

        actor = nb_actor()
        if actor and actor.id not in nb_round_done:
            nb_round_done.append(actor.id)

        nb_selected_idx = None
        alive = [n for n in nb_party if n.bt_hp > 0]
        pending = [n for n in alive if n.id not in nb_round_done]

        if pending:
            return None

        # 全队都动过了 → 敌人反击一次，进入下一回合
        nb_round_done = []
        enemy_txt = nb_enemy_act()
        # 防御/护盾只覆盖这一次反击，反击结算完再清掉（否则护盾永远不生效）
        nb_defending = False
        nb_turn += 1
        return enemy_txt

    # ---------------- 指令结算（界面里直接调用） ----------------

    def nb_set_log(text, keep_prev=False):
        """战斗提示：默认替换；keep_prev 时保留上一行，最多两行"""
        global nb_log
        if not text:
            return
        if keep_prev and nb_log:
            lines = (nb_log + "\n" + text).split("\n")
            nb_log = "\n".join(lines[-2:])
        else:
            nb_log = text

    def nb_foe_pos(foe):
        """敌人在屏幕上的落点（**整数像素**，不是比例）。

        必须给 int：Ren'Py 的位置属性里 float 一律按「屏幕比例」解释，1209.6 会被当成
        1209.6 倍屏宽直接推出画面；只有 int 才是像素。"""
        if foe is None:
            return None
        s = nb_foe_slot(foe)
        return (int(s["cx"]), int(round(s["ypos"] + s["h"] * 0.5)))

    def nb_group_pos(targets):
        """单体 → 打在目标身上；多只 → 落在整片敌人区域的中心（整数像素）"""
        if not targets:
            return None
        if len(targets) == 1:
            return nb_foe_pos(targets[0])
        xs = [nb_foe_slot(t) for t in targets]
        cx = sum(s["cx"] for s in xs) / float(len(xs))
        cy = sum(s["ypos"] + s["h"] * 0.5 for s in xs) / float(len(xs))
        return (int(round(cx)), int(round(cy)))

    def nb_hit_targets(mode="one"):
        """技能的 target：all = 场上全部活着的敌人，其余按当前选中的目标"""
        if mode == "all":
            return nb_alive_enemies()
        foe = nb_current_target()
        return [foe] if foe else []

    def nb_heal_party(amount):
        """全队回复（倒下的不复活），返回实际回复总量"""
        total = 0
        for npc in nb_party:
            if npc.bt_hp <= 0:
                continue
            heal = min(amount, npc.bt_max_hp - npc.bt_hp)
            if heal > 0:
                npc.bt_hp += heal
                total += heal
        return total

    def nb_play_vfx(vid, pos=None):
        """把一支特效挂到界面最上层，返回播放时长（0 = 没有这支特效）。

        用 show_screen 独立挂一支特效，而不是在战斗界面里 add：
        战斗界面是 call screen 的，每次刷新都会重建 displayable，
        动态 add 进去的特效会被界面缓存吃掉（画面一片空）。"""
        if not vid or not vfx_spec(vid):
            return 0.0
        t0 = time.time()
        tag = "nbvfx_" + vid
        renpy.show_screen("nb_vfx_item", vid=vid, t0=t0, pos=pos, _tag=tag, _layer="screens")
        nb_vfx_list.append(dict(id=vid, name=tag, pos=pos, t0=t0))
        return vfx_dur(vid)

    def nb_clear_vfx():
        """撤掉正在播的特效（战斗结束 / 下一场开始都要清，避免残留）"""
        global nb_vfx_list
        for item in nb_vfx_list:
            tag = item.get("name")
            if tag:
                renpy.hide_screen(tag, layer="screens")
        nb_vfx_list = []

    def nb_act(action):
        """执行一次指令：伤害 / 治疗 / MP / CP 立刻结算。

        回合推进（敌人反击）和特效收尾交给界面上的 timer 调 nb_after_action()，
        这样玩家先看到特效与血条变化，再看到敌人还手。"""
        global nb_busy, nb_wait, nb_pending_turn, nb_phase, nb_defending

        if nb_busy or nb_phase != "player":
            return False
        actor = nb_actor()
        if actor is None:
            return False
        if not nb_alive_enemies():
            nb_phase = "victory"
            return True

        skills = nb_ally_skills(actor)
        special = nb_ally_special(actor)
        vfx = []
        text = ""

        if action == "attack":
            foe = nb_current_target()
            dmg = nb_damage(actor.bt_atk, 1.0, foe.def_)
            foe.hp = max(0, foe.hp - dmg)
            nb_add_cp(actor, 25)
            text = "%s 挥出一击，对 %s 造成 %d 点伤害。" % (actor.name, foe.name, dmg)

        elif action == "special":
            if actor.bt_cp < special.get("cp", 100):
                nb_set_log("%s 的 CP 还没攒满，放不出【%s】。" % (actor.name, special["name"]))
                return False
            targets = nb_hit_targets(special.get("target"))
            if not targets:
                nb_set_log("场上已经没有可以攻击的目标。")
                return False
            actor.bt_cp = 0
            # 奥义特写（全屏横幅）+ 命中特效（落在目标 / 敌阵中心）可以同时播
            if special.get("cutin"):
                vfx.append((special["cutin"], None))
            parts = []
            for foe in targets:
                dmg = nb_damage(actor.bt_atk, special["power"], foe.def_)
                foe.hp = max(0, foe.hp - dmg)
                parts.append("%s %d 点" % (foe.name, dmg))
            extra = ""
            heal = int(special.get("heal_party") or 0)
            if heal:
                extra = "，全队回复 %d HP" % nb_heal_party(heal)
            text = "%s 使出【%s】，对 %s造成伤害%s！" % (
                actor.name, special["name"], "、".join(parts), extra)
            if special.get("vfx"):
                vfx.append((special["vfx"], nb_group_pos(targets)))

        elif isinstance(action, tuple) and action[0] == "skill":
            sk = skills[action[1]]
            if actor.bt_mp < sk["cost"]:
                nb_set_log("%s 的 MP 不足，用不了【%s】。" % (actor.name, sk["name"]))
                return False

            if sk["kind"] == "heal":
                if actor.bt_hp >= actor.bt_max_hp:
                    nb_set_log("%s 现在毫发无伤，用不上【%s】。" % (actor.name, sk["name"]))
                    return False
                actor.bt_mp -= sk["cost"]
                heal = min(sk["heal"], actor.bt_max_hp - actor.bt_hp)
                actor.bt_hp += heal
                text = "%s 施展【%s】，回复 %d HP。" % (actor.name, sk["name"], heal)

            elif sk["kind"] == "shield":
                actor.bt_mp -= sk["cost"]
                heal = min(sk["heal"], actor.bt_max_hp - actor.bt_hp)
                actor.bt_hp += heal
                nb_defending = True
                nb_add_cp(actor, 10)
                text = "%s 张开【%s】，全队本回合受伤减半，回复 %d HP。" % (
                    actor.name, sk["name"], heal)

            else:
                targets = nb_hit_targets(sk.get("target"))
                if not targets:
                    nb_set_log("场上已经没有可以攻击的目标。")
                    return False
                actor.bt_mp -= sk["cost"]
                parts = []
                for foe in targets:
                    dmg = nb_damage(actor.bt_atk, sk["power"], foe.def_)
                    foe.hp = max(0, foe.hp - dmg)
                    parts.append("%s %d 点" % (foe.name, dmg))
                nb_add_cp(actor, 15)
                text = "%s 使出【%s】，对 %s造成伤害。" % (
                    actor.name, sk["name"], "、".join(parts))
                if sk.get("vfx"):
                    vfx.append((sk["vfx"], nb_group_pos(targets)))

        elif action == "potion":
            if inventory.get("potion", 0) <= 0:
                nb_set_log("背包里没有治疗药水了。")
                return False
            if actor.bt_hp >= actor.bt_max_hp:
                nb_set_log("%s 现在毫发无伤，不用浪费药水。" % actor.name)
                return False
            inventory["potion"] -= 1
            # 回复量只有一个来源：items.json 的 apply.hp
            heal = min(item_value("potion", "hp"), actor.bt_max_hp - actor.bt_hp)
            actor.bt_hp += heal
            text = "%s 灌下治疗药水，回复 %d HP（剩余 %d 瓶）。" % (
                actor.name, heal, inventory["potion"])

        elif action == "flee":
            nb_phase = "flee"
            nb_pending_turn = False
            nb_busy = False
            nb_selected_idx = None
            nb_set_log("队伍向后撤了几步，退到林子边缘。")
            return True

        else:
            return False

        nb_set_log(text)
        nb_pending_turn = True
        nb_busy = True
        waits = [nb_play_vfx(vid, pos) for vid, pos in vfx]
        nb_wait = max(waits) if waits else 0.12

        if nb_current_target() is None:
            nb_phase = "victory"
            nb_pending_turn = False
            nb_set_log(text + "\n最后一只魔物倒下了！")
        return True

    def nb_after_action():
        """特效放完 / 顿帧结束：清掉特效，推进回合（敌人反击）"""
        global nb_busy, nb_wait, nb_pending_turn, nb_vfx_list
        if not nb_busy:
            return
        nb_busy = False
        nb_wait = 0.0
        nb_clear_vfx()
        if nb_phase != "player":
            nb_pending_turn = False
            return
        if nb_pending_turn:
            nb_pending_turn = False
            enemy_txt = nb_end_actor_turn()
            if enemy_txt:
                nb_set_log(enemy_txt, keep_prev=True)

    def nb_player_action(action):
        """脚本 / 自测用的同步版本：执行指令并立刻推进回合。

        界面上走的是 nb_act + 动画结束后的 nb_after_action()，两者结算结果一致。"""
        if not nb_act(action):
            return
        nb_after_action()

# 敌人立绘的呼吸动画：以脚底（底部居中）为支点轻微缩放 + 上下浮动，约 3.4s 一个周期。
# 位置交给外层按钮（按钮就是点击区域），这里只管动，避免「看得见的地方点不到」。
transform nb_enemy_breathe(w, h):
    fit "contain"
    xysize (w, h)
    subpixel True
    block:
        ease 1.7 zoom 1.022 yoffset -3
        ease 1.7 zoom 1.0 yoffset 0
        repeat


# 选中目标的角标：位置由调用方给（xpos 写在 transform 里，避免和 text 的定位打架），
# 再轻轻上下浮动，别太抢戏
transform nb_target_mark(cx, cy):
    xanchor 0.5
    xpos cx
    ypos cy
    block:
        ease 0.5 yoffset -4
        ease 0.5 yoffset 0
        repeat


# ---------------- 战斗状态 ----------------

default nb_enemies = []          # 场上敌人列表（1~2 只）
default nb_target_index = 0      # 当前攻击目标
default nb_party = []            # 出战同伴对象列表（最多 4 人）
default nb_selected_idx = None   # 点击立绘选中的同伴下标
default nb_round_done = []       # 本回合已行动过的同伴 id
default nb_turn = 1
default nb_log = ""
default nb_defending = False
default nb_phase = "idle"        # idle / player / victory / defeat / flee
default nb_show_status = True    # 底部状态栏默认展开，右下角按钮 / Tab 键可收起
default nb_busy = False          # 指令结算 / 特效播放中：锁住输入
default nb_wait = 0.0            # 本次指令要等多久（有特效=特效时长，否则 0.12s 顿帧）
default nb_pending_turn = False  # 特效放完后是否要推进回合（敌人反击）
default nb_vfx_list = []         # 正在播放的特效：[{id, pos, t0}]


# ---------------- 战斗界面 ----------------


# 一支技能特效：图 + 落点 + 动画，全部来自 data/vfx.json；界面只负责把它挂到画面上
screen nb_vfx_item(vid, t0, pos):
    # 必须压过战斗界面：call screen 的界面是同层的，zorder 低了会被它盖住
    zorder 999
    $ spec = vfx_spec(vid)
    if spec:
        $ vpath = "images/vfx/" + spec["file"]
        $ vpos = vfx_pos(vid, pos)
        $ vsize = vfx_base_size(vid)
        $ vpix = renpy.image_size(vpath)
        $ vzoom = float(vsize[0]) / float(vpix[0] or 1)
        $ vdisp = Transform(Transform(vpath, zoom=vzoom), xanchor=0.5, yanchor=0.5, xpos=vpos[0], ypos=vpos[1], rotate_pad=False, function=_vfx_anim(spec, t0))
        add vdisp


screen nb_battle_screen():
    modal True
    default nb_show_skills = False

    add "bg_battle"

    $ nb_cur = nb_actor()
    $ nb_skills = nb_ally_skills(nb_cur)
    $ nb_sp = nb_ally_special(nb_cur)

    # ================= 敌人：立绘 + 头顶雕花牌匾（点立绘或名牌都能切目标） =================
    for _i, _foe in enumerate(nb_enemies):
        if _foe.hp > 0:
            $ _s = nb_foe_slot(_foe)
            $ _tgt = (_i == nb_target_index)

            # 立绘整块就是按钮：看到哪儿就能点到哪儿，不用去够头顶那块小牌子
            button:
                xysize (_s["w"], _s["h"])
                background None
                hover_background None
                padding (0, 0)
                xanchor 0.5
                xpos _s["cx"]
                ypos _s["ypos"]
                action SetVariable("nb_target_index", _i)
                alt ("锁定 " + _foe.name)
                add _foe.sprite_battle at nb_enemy_breathe(_s["w"], _s["h"])

            button:
                background None
                hover_background None
                padding (0, 0)
                xanchor 0.5
                xpos _s["cx"]
                ypos _s["plate_y"]
                action SetVariable("nb_target_index", _i)
                alt ("选择目标 " + _foe.name)
                fixed:
                    xysize (NB_PLATE_W, NB_PLATE_H)
                    add Transform("images/ui/enemy_hp_frame.png",
                                  xysize=(NB_PLATE_W, NB_PLATE_H))
                    text _foe.name:
                        xalign 0.5
                        ypos NB_PLATE_NAME_CY
                        yanchor 0.5
                        size 25
                        bold True
                        color ("#ffd887" if _tgt else "#f7efe0")
                        outlines [(2, "#120d09", 0, 0)]
                    fixed:
                        xpos NB_PLATE_BAR_X
                        ypos NB_PLATE_BAR_Y
                        use nb_gauge(_foe.hp, _foe.max_hp,
                                     NB_PLATE_BAR_W, NB_PLATE_BAR_H, "enemy", False)

            # 选中标记：牌匾上方的金色「▼ 目标」
            if _tgt:
                text "▼ 目标":
                    size 18
                    bold True
                    color "#ffd573"
                    outlines [(2, "#120d09", 0, 0)]
                    at nb_target_mark(_s["cx"], _s["plate_y"] - 34)



    # ================= 战斗提示（顶部一行，低调） =================
    text nb_log:
        xalign 0.5
        ypos 16
        style "nb_small_text"
        size 21
        color "#f8efdd"
        xmaximum 1000
        text_align 0.5
        line_spacing 3

    # ================= 底部：四名同伴的背影立绘（点击下指令） =================
    # 立绘按 500x760 显示：头顶落在 y≈402，脚部自然出屏，与参考图一致
    for _i in range(4):
        $ _npc = nb_party[_i] if _i < len(nb_party) else None
        $ _cx = 240 + 480 * _i
        if _npc:
            $ _down = _npc.bt_hp <= 0
            $ _acted = _npc.id in nb_round_done
            button:
                background None
                hover_background None
                padding (0, 0)
                xanchor 0.5
                xpos _cx
                ypos 428
                action [Function(nb_select_ally, _i),
                        SetScreenVariable("nb_show_skills", False)]
                sensitive (not _down and not _acted and not nb_busy)
                alt ("选择 " + _npc.name)
                add Transform(nb_ally_sprite(_npc), fit="contain", xysize=(460, 690),
                              alpha=(0.42 if (_down or _acted) else 1.0))

    # ================= 指令面板（点立绘后在左下展开） =================
    if nb_cur:
        $ _tgt_now = nb_current_target()
        # 打谁一目了然；点敌人立绘或名牌就能换（放在面板上方，不挤按钮）
        text ("攻击目标：" + (_tgt_now.name if _tgt_now else "—")):
            xpos 368
            ypos 284
            size 19
            bold True
            color "#ffd573"
            outlines [(2, "#120d09", 0, 0)]
        frame:
            style "nb_panel_outer"
            xpos 320
            ypos 322
            vbox:
                xsize 210
                spacing 6
                for _label, _act, _ok in [
                    ("普攻", "attack", True),
                    ("技能", "skill_menu", True),
                    ("S技", "special", nb_cur.bt_cp >= nb_sp["cp"]),
                    ("道具", "potion", inventory.get("potion", 0) > 0),
                    ("逃跑", "flee", True),
                ]:
                    button:
                        style "nb_cmd_btn"
                        sensitive (_ok and not nb_busy)
                        alt _label
                        if _act == "skill_menu":
                            action ToggleScreenVariable("nb_show_skills")
                            selected nb_show_skills
                        else:
                            action [Function(nb_act, _act),
                                    SetScreenVariable("nb_show_skills", False)]
                        text _label:
                            style "nb_cmd_btn_text"

        # ================= 二级技能表（点「技能」向右展开） =================
        if nb_show_skills:
            frame:
                style "nb_skill_panel"
                xpos 638
                ypos 422
                vbox:
                    spacing 4
                    for _i, _sk in enumerate(nb_skills):
                        button:
                            style "nb_skill_row"
                            sensitive (nb_cur.bt_mp >= _sk["cost"] and not nb_busy)
                            alt _sk["name"]
                            action [Function(nb_act, ("skill", _i)),
                                    SetScreenVariable("nb_show_skills", False)]
                            hbox:
                                xfill True
                                text _sk["name"]:
                                    style "nb_skill_row_text"
                                    yalign 0.5
                                text ("MP %d" % _sk["cost"]):
                                    style "nb_skill_row_text"
                                    size 22
                                    color "#f0cf8e"
                                    xalign 1.0
                                    yalign 0.5

    # ================= 底部同伴状态栏（panel_status_bg 卡片，可隐藏） =================
    if nb_show_status:
        hbox:
            xalign 0.5
            ypos 934
            spacing 12
            for _i in range(4):
                $ _npc = nb_party[_i] if _i < len(nb_party) else None
                $ _active = (_i == nb_selected_idx and _npc and _npc.bt_hp > 0)
                frame:
                    style "nb_status_card"
                    xysize (444, 130)
                    if _npc:
                        fixed:
                            xysize (376, 90)
                            text (("▶ " if _active else "")
                                  + (_npc.name if _npc.bt_hp > 0 else _npc.name + "（倒下）")):
                                size 22
                                bold True
                                xalign 0.5
                                ypos 0
                                color ("#ffe4a3" if _active
                                       else ("#8a8072" if _npc.bt_hp <= 0 else "#f7efe0"))
                                outlines [(2, "#120d09", 0, 0)]
                            fixed:
                                xalign 0.5
                                ypos 44
                                use nb_gauge(_npc.bt_hp, _npc.bt_max_hp, 376, 18, "red")
                            fixed:
                                xalign 0.5
                                ypos 64
                                use nb_gauge(_npc.bt_mp, _npc.bt_max_mp, 376, 14, "cyan")
                            fixed:
                                xalign 0.5
                                ypos 80
                                use nb_gauge(_npc.bt_cp, _npc.bt_max_cp, 376, 10, "gold")
                    else:
                        text "空位":
                            style "nb_small_text"
                            size 20
                            color "#6a5f4d"
                            align (0.5, 0.5)

    # ================= 右下角：状态栏开关 =================
    # 状态栏展开时按钮上移，避免压在最后一张状态卡上
    button:
        style "nb_corner_btn"
        xanchor 1.0
        xpos 1.0
        xoffset -30
        yanchor 1.0
        ypos 1.0
        yoffset (-176 if nb_show_status else -28)
        action ToggleVariable("nb_show_status")
        alt ("隐藏状态栏" if nb_show_status else "显示状态栏")
        hbox:
            spacing 10
            add ("images/ui/panels/arrow_down_gold.png" if nb_show_status
                 else "images/ui/panels/arrow_up_gold.png"):
                yalign 0.5
            text ("隐藏状态栏" if nb_show_status else "显示状态栏"):
                style "nb_corner_btn_text"
                yalign 0.5

    # ================= 指令收尾 =================
    # 有特效就等特效放完；没有也给 0.12s 顿帧，让血条变化看得见。
    # 结算完再推进回合（敌人反击），玩家就不会「技能和还手同时跳出来」。
    if nb_busy:
        timer nb_wait action Function(nb_after_action)
    elif nb_phase != "player":
        timer 0.05 action Return(nb_phase)

    key "K_TAB" action ToggleVariable("nb_show_status")

    key "game_menu" action NullAction()


# ---------------- 战斗流程 ----------------

label nb_start_battle:
    if not recruited_npcs:
        "你身后空无一人——现在还没有同伴能替你上场。"
        return

    $ nb_prepare("forest")

    # 指令在界面里即时结算（伤害 / 特效），回合推进由界面的 timer 负责；
    # 胜负判定后界面自己返回，这里只看 nb_phase。
    while nb_phase == "player":
        call screen nb_battle_screen

    if nb_phase == "victory":
        call nb_settle_victory
    elif nb_phase == "flee":
        call nb_settle_flee
    else:
        call nb_settle_defeat

    return


label nb_settle_victory:
    $ nb_gain_exp = sum(e.exp_reward for e in nb_enemies)
    $ nb_gain_gold = sum(e.gold_reward for e in nb_enemies)
    $ nb_foe_names = "、".join(e.name for e in nb_enemies)
    $ nb_up = player.gain_exp(nb_gain_exp)
    $ player.gold += nb_gain_gold
    # 素材掉落 + 任务击杀计数（顺序要在发经验之后，任务进度才看得到最新等级）
    $ nb_drops = nb_roll_drops(nb_enemies)
    # 装备掉落：逐只怪按掉落池掷一次，入库的是独立实例
    $ nb_equip_drops = equip_roll_battle_drops(nb_enemies)
    $ quest_record_victory(nb_enemies)
    $ nb_quest_lines = quest_victory_lines(nb_enemies)
    $ nb_quest_text = "\n".join(nb_quest_lines)
    $ nb_drop = 0
    if random.random() < 0.4:
        $ nb_drop = 1
        $ inventory["potion"] = inventory.get("potion", 0) + 1

    "队伍收起了架势。[nb_foe_names] 倒下了。"
    "战斗结束。获得 [nb_gain_exp] 经验、[nb_gain_gold] 金币。"
    if nb_drops:
        $ nb_drop_text = "、".join("%s ×%d" % (item_name(i), c) for i, c in nb_drops.items())
        "从它们身上还刮下了：[nb_drop_text]。"
    if nb_equip_drops:
        $ nb_equip_text = "、".join(equip_drop_label(d["item"], d["quality"]) for d in nb_equip_drops)
        "装备战利品：[nb_equip_text]。"
    if nb_drop:
        "还在草丛里摸到 1 瓶还算完好的治疗药水。"
    if nb_quest_lines:
        "[nb_quest_text]"
    if nb_up:
        "等级提升到 Lv.[player.level]！HP/MP 回满，各项属性成长。"
    return


label nb_settle_flee:
    "队伍退到林子边缘，谁都没有受伤。"
    "这趟什么也没带回来。"
    return


label nb_settle_defeat:
    $ nb_lost = min(player.gold, max(10, int(player.gold * 0.1)))
    $ player.gold -= nb_lost
    $ player.full_restore()
    $ nb_ally_revive(0.4)
    "金币散了一地，魔物低头去捡。等它们再抬头，对面已经退到了林子边缘。"
    "同伴们互相搀着，谁都没说话。"
    "损失 [nb_lost] 金币。倒下的同伴恢复了一点体力。"
    return
