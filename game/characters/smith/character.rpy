# characters/glen/character.rpy —— 铁匠 格伦（武器强化）
#
# 强化价格与数值都属于这个角色，写在文件末尾的 init 里，公共脚本不再掺和。

define smith = Character("铁匠 格伦", color="#d9a673")


init -90 python:

    register_character(dict(
        id="smith",
        name="铁匠 格伦",
        short="格伦",
        title="村口铁匠",
        role="npc",
        color="#d9a673",
        speaker="smith",
        assets=dict(image="char_blacksmith", portrait="char_blacksmith.png"),
        village=dict(
            label="npc_smith",
            places=[dict(loc="gate", x=0.32, act="smith")],
        ),
    ))


init python:

    SMITH_BASE_GOLD = 120
    SMITH_FANG_COST = 2

    def smith_cost_gold():
        return SMITH_BASE_GOLD + 40 * smith_level

    def smith_upgrade():
        """消耗金币 + 狼牙强化武器：每级攻击 +3"""
        global smith_msg, smith_level
        cost = smith_cost_gold()
        if player.gold < cost:
            smith_msg = "格伦：「%d 金，一分不能少。你这点钱连煤都买不起。」" % cost
            return
        if inventory.get("wolf_fang", 0) < SMITH_FANG_COST:
            smith_msg = "格伦：「光有钱没用，得给我 %d 颗狼牙——那东西硬，掺进刃里才咬得住。」" % SMITH_FANG_COST
            return
        player.gold -= cost
        inventory["wolf_fang"] = inventory.get("wolf_fang", 0) - SMITH_FANG_COST
        smith_level += 1
        player.atk += 3
        smith_msg = "格伦把剑往水里一淬，白汽腾起来。「成了。攻击力 %d。」" % player.atk


default smith_level = 0
default smith_msg = ""
