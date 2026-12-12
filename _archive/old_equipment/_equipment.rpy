# characters/_equipment.rpy —— 冒险者名录共用的装备仓库（共享数据，不属于某个角色）
#
# 数据来源：D:/DownLoad/code_artifact.html 的 EQUIPMENT_DB / SLOT_META / STAT_LABELS，
# 16 件装备、4 个槽位、7 项属性、品质颜色与战力权重都照抄，不自行改数值。
# 角色自己的默认配装写在各自 character.rpy 的 roster.default_equip 里。

init -95 python:

    ROSTER_SLOTS = [
        ("weapon", "主手武器"),
        ("armor", "身体防具"),
        ("accessory", "饰品护符"),
        ("relic", "圣物魔导器"),
    ]

    ROSTER_STATS = [
        ("hp", "生命上限", "HP", ""),
        ("mp", "魔力上限", "MP", ""),
        ("atk", "物理/魔法攻击", "ATK", ""),
        ("def", "物理/魔法防御", "DEF", ""),
        ("spd", "敏捷行动速度", "SPD", ""),
        ("crit", "暴击率", "CRIT", "%"),
        ("endurance", "精神耐力", "END", ""),
    ]

    ROSTER_RARITY = {
        "common": ("普通", "#b9b2a4"),
        "rare": ("精良", "#7dd3fc"),
        "epic": ("史诗", "#c084fc"),
        "legendary": ("传说", "#ffd573"),
    }

    # 战力权重（HTML 的 computeTotalStats 同款）
    ROSTER_POWER_W = dict(hp=0.4, mp=0.5, atk=3.2, spd=2.0, crit=3.0, endurance=2.2)
    ROSTER_POWER_W["def"] = 2.5

    def _eq(iid, name, slot, rarity, desc, hp, mp, atk, de, spd, crit, endurance):
        st = dict(hp=hp, mp=mp, atk=atk, spd=spd, crit=crit, endurance=endurance)
        st["def"] = de
        return dict(id=iid, name=name, slot=slot, rarity=rarity, desc=desc, stats=st)

    EQUIPMENT_DB = [
        # ---- 武器 ----
        _eq("wp_herb_staff", "月光草木杖", "weapon", "rare",
            "镶嵌着荧光月光草晶石的木杖，提升治愈量与精神集中力。",
            20, 35, 18, 4, 3, 2, 6),
        _eq("wp_mithril_sword", "秘银骑士长剑", "weapon", "epic",
            "王都工匠以秘银锻造的制式长剑，攻守兼备。",
            35, 10, 34, 12, 5, 6, 4),
        _eq("wp_shadow_daggers", "暮色双生短刃", "weapon", "epic",
            "淬有暗影草汁液的双匕首，大幅提高先手速度与暴击率。",
            10, 15, 31, 2, 14, 14, 3),
        _eq("wp_astral_tome", "星辉咏唱魔导书", "weapon", "rare",
            "记录着星辰术式的古籍，充盈着纯净魔力。",
            15, 45, 26, 3, 4, 5, 5),
        _eq("wp_valkyrie_spear", "苍穹誓约圣枪", "weapon", "legendary",
            "女武神所持有的神圣长枪，枪锋流转着破邪金光。",
            55, 30, 48, 15, 11, 12, 10),
        # ---- 防具 ----
        _eq("ar_herbalist_apron", "森林草药师围裙装", "armor", "common",
            "缝有多个草药收纳袋的亚麻长裙，散发着安神草香。",
            30, 20, 2, 12, 4, 0, 8),
        _eq("ar_vanguard_plate", "白银狮心胸甲", "armor", "epic",
            "厚实的精钢胸甲，能够正面抵御魔物的猛烈冲撞。",
            85, 5, 4, 30, -2, 0, 7),
        _eq("ar_dragon_leather", "幼龙鳞片轻甲", "armor", "epic",
            "以柔韧龙鳞鞣制的紧身皮甲，兼顾高机动性与防护力。",
            50, 15, 8, 20, 9, 5, 6),
        _eq("ar_starlight_robe", "织星者丝绸法袍", "armor", "rare",
            "以魔蚕丝编织的轻盈长袍，能有效隔绝外界的精神干扰。",
            35, 40, 6, 14, 5, 3, 11),
        # ---- 饰品 ----
        _eq("ac_dew_pendant", "晨露翡翠吊坠", "accessory", "rare",
            "内部封印着一滴清晨露水的翡翠，佩戴后头脑格外清醒。",
            25, 25, 4, 6, 4, 2, 12),
        _eq("ac_crimson_ring", "绯红誓约指环", "accessory", "legendary",
            "象征深厚羁绊的红宝石金戒，大幅增强灵魂共鸣与抗压耐力。",
            45, 35, 14, 10, 8, 8, 18),
        _eq("ac_wind_boots", "疾风羽毛护符", "accessory", "rare",
            "以狮鹫尾羽制成的护符，让行动步伐轻快如风。",
            15, 10, 6, 4, 12, 7, 3),
        _eq("ac_iron_will_band", "静心黑曜石手环", "accessory", "common",
            "打磨光滑的黑曜石手环，有助于在高压环境下稳住心神。",
            20, 10, 0, 8, 1, 0, 14),
        # ---- 圣物 ----
        _eq("rl_sage_stone", "贤者之石残片", "relic", "legendary",
            "蕴含炼金术巅峰奥秘的赤红结晶，全面增幅持有者潜能。",
            40, 50, 20, 14, 6, 9, 15),
        _eq("rl_aroma_censer", "迷迭香安神香炉", "relic", "rare",
            "艾琳随身携带的精致小香炉，袅袅青烟能大幅平复燥热。",
            30, 30, 8, 8, 3, 2, 16),
        _eq("rl_oath_chalice", "黄金黎明圣杯", "relic", "epic",
            "刻满古代祝福铭文的圣杯，赋予同伴不屈的斗志。",
            60, 25, 12, 16, 4, 4, 12),
    ]

    def roster_base(hp, mp, atk, de, spd, crit, endurance):
        """角色基础属性表（def 是保留字，统一在这里补进 dict）"""
        st = dict(hp=hp, mp=mp, atk=atk, spd=spd, crit=crit, endurance=endurance)
        st["def"] = de
        return st

    def equip_get(iid):
        for it in EQUIPMENT_DB:
            if it["id"] == iid:
                return it
        return None

    def equip_slot_label(slot):
        for key, label in ROSTER_SLOTS:
            if key == slot:
                return label
        return slot
