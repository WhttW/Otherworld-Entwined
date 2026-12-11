# 03_normal_battle.rpy —— 普通回合制战斗（逻辑 + UI，所有符号统一 nb_ 前缀）

init python:
    import random

    class nb_Enemy:
        """普通战斗敌人"""

        def __init__(self, name, hp, atk, def_, exp_reward, gold_reward, sprite):
            self.name = name
            self.max_hp = hp
            self.hp = hp
            self.atk = atk
            self.def_ = def_
            self.exp_reward = exp_reward
            self.gold_reward = gold_reward
            self.sprite = sprite

    # 各区域的敌人图鉴：lv 为建议挑战等级，数值随主角等级成长
    NB_ENEMY_TABLE = {
        "forest": [
            dict(name="腐化史莱姆", hp=90, atk=16, def_=6, exp=55, gold=22, lv=1, sprite="char_slime"),
            dict(name="荒野狼", hp=150, atk=24, def_=10, exp=95, gold=45, lv=3, sprite="char_wolf"),
        ],
    }

    def nb_damage(atk, scale, defense):
        """伤害公式（README 锁定）：max(1, 攻击力 * 倍率 - 防御)"""
        return max(1, int(atk * scale - defense))

    def nb_make_enemy(area):
        """按区域与主角等级生成敌人"""
        table = NB_ENEMY_TABLE.get(area, NB_ENEMY_TABLE["forest"])
        pool = [e for e in table if e["lv"] <= player.level + 1] or table[:1]
        base = random.choice(pool)
        gap = max(0, player.level - base["lv"])
        scale = 1 + 0.18 * gap
        return nb_Enemy(
            base["name"],
            int(base["hp"] * scale),
            int(base["atk"] + 2 * gap),
            base["def_"] + gap,
            int(base["exp"] * scale),
            int(base["gold"] * scale),
            base["sprite"],
        )

    def nb_prepare(area="forest"):
        global nb_enemy, nb_turn, nb_log, nb_auto, nb_defending, nb_phase
        nb_enemy = nb_make_enemy(area)
        nb_turn = 1
        nb_auto = False
        nb_defending = False
        nb_phase = "player"
        nb_log = "野生的 %s 从林子里扑了出来！" % nb_enemy.name

    def nb_enemy_act():
        """敌人回合，返回本回合提示文本"""
        global nb_phase
        dmg = max(1, int(nb_enemy.atk * random.uniform(0.9, 1.1) - player.def_))
        if nb_defending:
            dmg = max(1, int(dmg * 0.5))
        player.hp = max(0, player.hp - dmg)
        if player.hp <= 0:
            nb_phase = "defeat"
            return "%s 的反击造成 %d 点伤害，你倒下了……" % (nb_enemy.name, dmg)
        return "%s 反击，造成 %d 点伤害。" % (nb_enemy.name, dmg)

    def nb_player_action(action):
        """执行一个玩家回合（含敌方响应）"""
        global nb_turn, nb_log, nb_phase, nb_defending

        if nb_phase != "player":
            return

        # 自动战斗：敌人血厚就用重击，否则普攻
        if action == "auto":
            action = "heavy" if player.mp >= 15 and nb_enemy.hp > player.atk * 1.8 else "attack"

        nb_defending = False
        lines = []

        if action == "attack":
            dmg = nb_damage(player.atk, 1.0, nb_enemy.def_)
            nb_enemy.hp = max(0, nb_enemy.hp - dmg)
            lines.append("你挥出普通攻击，造成 %d 点伤害。" % dmg)

        elif action == "heavy":
            if player.mp >= 15:
                player.mp -= 15
                dmg = nb_damage(player.atk, 1.8, nb_enemy.def_)
                nb_enemy.hp = max(0, nb_enemy.hp - dmg)
                lines.append("【重击】消耗 15 MP，造成 %d 点伤害。" % dmg)
            else:
                nb_log = "MP 不足，无法使用重击。"
                return      # 不消耗回合

        elif action == "assist":
            if recruited_npcs:
                npc = npc_db[recruited_npcs[0]]
                dmg = nb_damage(player.atk * 0.3 + npc.assist_power, 0.9, nb_enemy.def_)
                heal = npc.assist_power * 2
                nb_enemy.hp = max(0, nb_enemy.hp - dmg)
                player.hp = min(player.max_hp, player.hp + heal)
                lines.append("%s 使用【%s】：造成 %d 伤害，回复 %d HP。" % (
                    npc.name, npc.assist_skill_name, dmg, heal))
            else:
                nb_log = "还没有可以助战的同伴。"
                return

        elif action == "defend":
            nb_defending = True
            heal = int(player.max_hp * 0.2)
            player.hp = min(player.max_hp, player.hp + heal)
            lines.append("你摆出防御姿态，回复 %d HP，本回合受伤减半。" % heal)

        elif action == "potion":
            if inventory.get("potion", 0) > 0:
                inventory["potion"] -= 1
                heal = min(50, player.max_hp - player.hp)
                player.hp += heal
                lines.append("你喝下治疗药水，回复 %d HP（剩余 %d 瓶）。" % (
                    heal, inventory["potion"]))
            else:
                nb_log = "背包里没有治疗药水了。"
                return

        # 敌人被击败
        if nb_enemy.hp <= 0:
            nb_phase = "victory"
            lines.append("%s 倒下了！" % nb_enemy.name)
            nb_log = "\n".join(lines)
            return

        lines.append(nb_enemy_act())
        nb_turn += 1
        nb_log = "\n".join(lines)


# ---------------- 战斗状态 ----------------

default nb_enemy = None
default nb_turn = 1
default nb_log = ""
default nb_auto = False
default nb_defending = False
default nb_phase = "idle"       # idle / player / victory / defeat


# ---------------- 战斗界面 ----------------

screen nb_battle_screen():
    modal True
    add "bg_battle"

    # 顶部：回合数与自动战斗
    frame:
        xalign 0.5
        ypos 26
        xsize 660
        padding (20, 10)
        hbox:
            xalign 0.5
            spacing 48
            text "第 [nb_turn] 回合" size 30
            textbutton ("自动战斗：开" if nb_auto else "自动战斗：关"):
                action ToggleVariable("nb_auto")
                text_size 26
                text_color "#a678ff"

    # 敌方立绘：等比放进 380x560 的框（占位色块和 1080x1440 真实立绘都能自适应）
    add Transform(nb_enemy.sprite, fit="contain", xysize=(380, 560)):
        xalign 0.5
        ypos 130

    # 我方面板
    frame:
        xpos 70
        ypos 190
        xsize 480
        padding (26, 20)
        vbox:
            spacing 8
            text "主角  Lv.[player.level]" size 30 color "#7fc4ff"
            text "HP  [player.hp] / [player.max_hp]" size 24
            bar value StaticValue(player.hp, player.max_hp) xsize 420 ysize 18
            text "MP  [player.mp] / [player.max_mp]" size 24
            bar value StaticValue(player.mp, player.max_mp) xsize 420 ysize 14
            text "ATK [player.atk]     DEF [player.def_]" size 22 color "#9b9bae"

    # 敌方面板
    frame:
        xalign 0.96
        ypos 190
        xsize 480
        padding (26, 20)
        vbox:
            spacing 8
            text "[nb_enemy.name]" size 30 color "#ff8f8f" xalign 1.0
            text "HP  [nb_enemy.hp] / [nb_enemy.max_hp]" size 24 xalign 1.0
            bar value StaticValue(nb_enemy.hp, nb_enemy.max_hp) xsize 420 ysize 18
            text "ATK [nb_enemy.atk]     DEF [nb_enemy.def_]" size 22 color "#9b9bae" xalign 1.0

    # 战斗日志
    frame:
        xalign 0.5
        ypos 760
        xsize 1300
        ysize 150
        padding (26, 16)
        text nb_log size 26 line_spacing 8

    # 行动按钮（Return 交给战斗主循环）
    hbox:
        xalign 0.5
        yalign 0.92
        spacing 16
        textbutton "普通攻击" action Return("attack")
        textbutton "重击 (15MP)" action Return("heavy")
        textbutton "同伴助战" action Return("assist") sensitive bool(recruited_npcs)
        textbutton "防御/回血" action Return("defend")
        textbutton ("药水 x%d" % inventory.get("potion", 0)):
            action Return("potion")
            sensitive inventory.get("potion", 0) > 0

    # 自动战斗：定时自动出手
    if nb_auto and nb_phase == "player":
        timer 0.6 repeat True action Return("auto")

    key "game_menu" action NullAction()


# ---------------- 战斗流程 ----------------

label nb_start_battle:
    $ nb_prepare("forest")

    while nb_phase == "player":
        call screen nb_battle_screen
        $ nb_player_action(_return)

    if nb_phase == "victory":
        call nb_settle_victory
    else:
        call nb_settle_defeat

    return


label nb_settle_victory:
    $ nb_gain_exp = nb_enemy.exp_reward
    $ nb_gain_gold = nb_enemy.gold_reward
    $ nb_up = player.gain_exp(nb_gain_exp)
    $ player.gold += nb_gain_gold
    $ nb_drop = 0
    if random.random() < 0.4:
        $ nb_drop = 1
        $ inventory["potion"] = inventory.get("potion", 0) + 1

    "[nb_enemy.name] 倒下了。获得 [nb_gain_exp] 经验、[nb_gain_gold] 金币。"
    if nb_drop:
        "你从它身上摸到 1 瓶还算完好的治疗药水。"
    if nb_up:
        "等级提升到 Lv.[player.level]！HP/MP 回满，各项属性成长。"
    return


label nb_settle_defeat:
    $ nb_lost = min(player.gold, max(10, int(player.gold * 0.1)))
    $ player.gold -= nb_lost
    $ player.full_restore()
    "眼前一黑，你被拖回了村口。"
    "村长帮你处理了伤口，代价是 [nb_lost] 金币。"
    return
