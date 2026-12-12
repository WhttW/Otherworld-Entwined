# 00_equipment.rpy —— 装备系统基础层
#
# 分工：
#   1. game/data/equipment.json 只放**装备主数据**：id / 名字 / 槽位 / 设计档位 tier / 描述 / 数值。
#      加一件装备就加一条，代码不用动。
#   2. 槽位表、属性表、战力权重、品级倍率属于**固定规则**，直接写死在本文件里
#      （这些是全系统共用的定义，改它们等于改规则，不该由数据文件散着决定）。
#   3. 「掉什么装备」由怪物决定：data/monsters.json 的 drops.equipment 给出装备 id 池、
#      掉落概率与品级权重（见 00_monsters.rpy 的 EQUIP_DROP_POOLS）。
#
# 品级是「纯倍率」：N ×1.0 / R ×1.25 / SR ×1.6 / SSR ×2.1。
# item.stats 记录的是该装备设计档位（tier）下的数值，掉成别的品级时按
# mult(掉落品级) / mult(设计档位) 等比换算 —— 既有默认配装的数值完全不变。
# 每次掉落都是一件独立实例（uid），同名同品级也不合并，实例存在 13_roster.rpy 的 equipment_bag。

init -96 python:
    import json as _json
    import random as _random

    # ---- 固定规则：槽位 ----
    ROSTER_SLOTS = [
        ("weapon", "主手武器"),
        ("armor", "身体防具"),
        ("accessory", "饰品护符"),
        ("relic", "圣物魔导器"),
    ]

    # ---- 固定规则：7 项属性（顺序即界面上的排列顺序）----
    ROSTER_STATS = [
        ("hp", "生命上限", "HP", ""),
        ("mp", "魔力上限", "MP", ""),
        ("atk", "物理/魔法攻击", "ATK", ""),
        ("def", "物理/魔法防御", "DEF", ""),
        ("spd", "敏捷行动速度", "SPD", ""),
        ("crit", "暴击率", "CRIT", "%"),
        ("endurance", "精神耐力", "END", ""),
    ]

    # ---- 固定规则：战力换算权重 ----
    ROSTER_POWER_W = {"hp": 0.4, "mp": 0.5, "atk": 3.2, "def": 2.5,
                      "spd": 2.0, "crit": 3.0, "endurance": 2.2}

    # ---- 固定规则：品级（纯倍率，无随机浮动）----
    # weight 是没写掉落权重的怪默认用的全局权重；gold 预留给以后的分/出售价。
    EQUIP_QUALITY_ORDER = ["N", "R", "SR", "SSR"]
    EQUIP_QUALITIES = {
        "N": dict(id="N", name="普通", mult=1.0, color="#b9b2a4", weight=62, gold=20),
        "R": dict(id="R", name="精良", mult=1.25, color="#7dd3fc", weight=26, gold=60),
        "SR": dict(id="SR", name="史诗", mult=1.6, color="#c084fc", weight=9, gold=150),
        "SSR": dict(id="SSR", name="传说", mult=2.1, color="#ffd573", weight=3, gold=400),
    }

    def equip_quality(qid):
        """品级元数据；写错品级时退回最低档，界面上不会崩"""
        return EQUIP_QUALITIES.get(qid) or EQUIP_QUALITIES[EQUIP_QUALITY_ORDER[0]]

    def equip_qname(qid):
        return equip_quality(qid)["name"]

    def equip_qcolor(qid):
        return equip_quality(qid)["color"]

    def equip_qrank(qid):
        """品级排序权重，越大越高"""
        try:
            return EQUIP_QUALITY_ORDER.index(qid)
        except ValueError:
            return -1

    def equip_qmult(qid):
        return float(equip_quality(qid)["mult"])

    # ---- 装备主数据（JSON）----
    def _equip_load():
        with renpy.file("data/equipment.json") as fh:
            return _json.loads(fh.read().decode("utf-8"))

    _EQUIP_DATA = _equip_load()

    EQUIPMENT_DB = []
    for _it in _EQUIP_DATA["items"]:
        _st = dict((k, 0) for k, _n, _s, _u in ROSTER_STATS)
        _st.update(_it.get("stats") or {})
        EQUIPMENT_DB.append(dict(
            id=_it["id"], name=_it["name"], slot=_it["slot"], tier=_it["tier"],
            desc=_it.get("desc", ""), stats=_st,
        ))
    EQUIP_BY_ID = dict((it["id"], it) for it in EQUIPMENT_DB)

    def equip_get(iid):
        return EQUIP_BY_ID.get(iid)

    def equip_exists(iid):
        """装备 id 是否在 data/equipment.json 里登记过。

        这是全系统唯一的「装备来源」判定：任何要造出一件装备的路径
        （角色初始配装、怪物掉落、迁移老存档）都必须先过这一关，
        不允许出现 JSON 里没有的装备。"""
        return bool(iid) and iid in EQUIP_BY_ID

    def roster_base(hp, mp, atk, de, spd, crit, endurance):
        """角色基础属性表（def 是保留字，统一在这里补进 dict）"""
        st = dict(hp=hp, mp=mp, atk=atk, spd=spd, crit=crit, endurance=endurance)
        st["def"] = de
        return st

    def equip_slot_label(slot):
        for key, label in ROSTER_SLOTS:
            if key == slot:
                return label
        return slot

    def equip_instance_stats(iid, quality):
        """某件装备在指定品级下的实际数值（品级纯倍率）"""
        item = equip_get(iid)
        if not item:
            return dict((k, 0) for k, _n, _s, _u in ROSTER_STATS)
        base = equip_qmult(item["tier"]) or 1.0
        ratio = equip_qmult(quality) / base
        out = dict((k, 0) for k, _n, _s, _u in ROSTER_STATS)
        for key, val in item["stats"].items():
            out[key] = int(round(val * ratio))
        return out

    # ---- 掉落掷点（掉落池来自怪物数据，由 00_monsters.rpy 建好）----

    def equip_roll_quality(pool_name=None):
        """按掉落池的品级权重掷一次品级；池子没写权重就用全局权重"""
        pool = EQUIP_DROP_POOLS.get(pool_name) or {}
        weights = pool.get("weights")
        if not weights:
            weights = dict((q, EQUIP_QUALITIES[q]["weight"]) for q in EQUIP_QUALITY_ORDER)
        total = float(sum(weights.get(q, 0) for q in EQUIP_QUALITY_ORDER)) or 1.0
        roll = _random.random() * total
        for qid in reversed(EQUIP_QUALITY_ORDER):
            roll -= weights.get(qid, 0)
            if roll <= 0:
                return qid
        return EQUIP_QUALITY_ORDER[0]

    def equip_roll_drop(foe_name):
        """一只怪掷一次装备掉落：返回 (装备 id, 品级) 或 None。
        掉落池里若混进了 JSON 里没有的 id，直接跳过，不会凭空造装备。"""
        pool = EQUIP_DROP_POOLS.get(foe_name)
        key = foe_name
        if not pool:
            pool = EQUIP_DROP_POOLS.get("__default__")
            key = None
        if not pool or not pool.get("items"):
            return None
        if _random.random() >= float(pool.get("chance", 0.0)):
            return None
        pool_ids = [iid for iid in pool["items"] if equip_exists(iid)]
        if not pool_ids:
            return None
        iid = _random.choice(pool_ids)
        return (iid, equip_roll_quality(key))

    def equip_drop_label(iid, quality):
        """掉落播报用的一小段富文本：{color}【SSR】苍穹誓约圣枪{/color}"""
        item = equip_get(iid)
        name = item["name"] if item else iid
        return "{color=%s}【%s】%s{/color}" % (equip_qcolor(quality), quality, name)
