# 00_stats.rpy —— 数值总入口（全项目唯一取数的地方）
#
# 规矩：**任何界面 / 战斗算数都走这里**，不要各自去翻 A 文件 B 文件再算一遍。
# 之前踩过的坑就是同一件事有两套算法：名录按角色表 base_stats 算、战斗按
# normal_battle + 等级成长算，于是「名录 Lv.12、状态页 Lv.1」这种错位。
#
# 唯一来源对照：
#   同伴等级         player.level（同伴跟主角同级）              —— ally_level()
#   同伴 1 级基准    characters/<id>/character.rpy:normal_battle  —— ally_base()
#   等级成长曲线     ALLY_GROWTH（本文件，唯一一份）              —— ally_base()
#   展示三项         roster.extra_stats（spd/crit/endurance）      —— ally_extra()
#   装备加成         data/equipment.json 的实例（13_roster 仓库） —— equip_bonus()
#   技能数值         data/skills.json                             —— 00_skills 的 nb_skill()/hb_skill_def()
#   道具数值 / 售价  data/items.json                              —— item_value()/item_price()
#   敌人数值         data/monsters.json                           —— 00_monsters
#
# 启动自检 stat_audit() 会把「同一项数值出现在两个地方」的情况报出来。

init -94 python:

    # 固定规则：同伴随等级成长的每级增量（全项目唯一一份）
    ALLY_GROWTH = dict(hp=16, mp=5, atk=4, def_=2)

    # 七项属性的键（与 00_equipment 的 ROSTER_STATS 对应，def_ 是战斗键名）
    STAT_ALL = ("hp", "mp", "atk", "def", "spd", "crit", "endurance")

    # 特殊战斗：她那条「满足度」槽的默认上限（角色可在 h_battle.max_satisfaction 覆盖）
    HB_SAT_MAX = 100

    # ---------------- 同伴 ----------------

    def ally_level(cid):
        """同伴等级：跟主角同级。

        普通战斗的成长本来就按 player.level 算，所以任何界面显示等级都必须调这里，
        不要在角色表里另写一个等级（第二套数就是错位的根源）。"""
        entry = npc_db.get(cid) if hasattr(npc_db, "get") else None
        lv = getattr(entry, "bt_level", 0) if entry is not None else 0
        return int(lv or player.level)

    def ally_base(cid, level=None):
        """1 级基准 + 等级成长（**不含装备**），返回战斗四项 hp/mp/atk/def_"""
        lv = ally_level(cid) if level is None else int(level)
        nb = char_nb(cid)
        seed = dict(hp=nb.get("max_hp", 110), mp=nb.get("max_mp", 40),
                    atk=nb.get("atk", 20), **_dkey(nb.get("def_", 8)))
        return dict((k, int(seed[k] + ALLY_GROWTH[k] * (lv - 1))) for k in ALLY_GROWTH)

    def _dkey(v):
        """def 是保留字，这里统一用 def_ 当键"""
        return {"def_": v}

    def ally_extra(cid):
        """展示用三项（敏捷 / 暴击 / 精神耐力）：只写在 roster.extra_stats，无成长"""
        extra = char_roster(cid).get("extra_stats") or {}
        return dict((k, int(extra.get(k, 0) or 0)) for k in ("spd", "crit", "endurance"))

    def equip_bonus(cid):
        """当前配装的属性加成（七项）。没有名录配置的角色返回全 0。"""
        out = dict((k, 0) for k in STAT_ALL)
        if not char_roster(cid):
            return out
        for _slot, _label in ROSTER_SLOTS:
            it = roster_item(cid, _slot)
            if not it:
                continue
            for k in out:
                out[k] += int(it["stats"].get(k, 0) or 0)
        return out

    def ally_panel(cid, level=None):
        """战斗面板四项（含装备）：普通战斗、状态页、名录都用这一个结果"""
        b = ally_base(cid, level)
        bon = equip_bonus(cid)
        return dict(hp=b["hp"] + bon["hp"], mp=b["mp"] + bon["mp"],
                    atk=b["atk"] + bon["atk"], **{"def_": b["def_"] + bon["def"]})

    def ally_total(cid, level=None):
        """名录用的七项总和（含装备）；bonus 另由 equip_bonus() 给"""
        b = ally_base(cid, level)
        bon = equip_bonus(cid)
        ex = ally_extra(cid)
        out = dict(hp=b["hp"] + bon["hp"], mp=b["mp"] + bon["mp"],
                   atk=b["atk"] + bon["atk"],
                   spd=ex["spd"] + bon["spd"], crit=ex["crit"] + bon["crit"],
                   endurance=ex["endurance"] + bon["endurance"])
        out["def"] = b["def_"] + bon["def"]
        return out

    def sat_max_of(cid):
        """特殊战斗满足度上限：唯一取数处（02 建 NPC、04 判胜负都用它）"""
        try:
            return int(char_h(cid).get("max_satisfaction") or HB_SAT_MAX)
        except (TypeError, ValueError):
            return HB_SAT_MAX

    # ---------------- 道具（数值 / 售价 / 效果文字） ----------------

    def _item_row(iid):
        return (ITEM_BY_ID.get(iid) if isinstance(ITEM_BY_ID, dict) else None) or {}

    def item_value(iid, key="hp"):
        """道具在 items.json 的 apply 数值（治疗药水 → 50 HP）"""
        try:
            return int((_item_row(iid).get("apply") or {}).get(key, 0) or 0)
        except (TypeError, ValueError):
            return 0

    def item_price(iid):
        """道具售价（items.json 的 price）"""
        try:
            return int(_item_row(iid).get("price", 0) or 0)
        except (TypeError, ValueError):
            return 0

    def item_effect_text(iid, sep="　", limit=0):
        """详情 / 货架上的效果摘要，直接取 items.json 的 effects，不再手写数字。
        limit>0 时只取前几条（货架一行放不下）"""
        bits = ["%s %s" % (e[0], e[1]) for e in (_item_row(iid).get("effects") or [])]
        if limit:
            bits = bits[:limit]
        return sep.join(bits)


init 10 python:

    def stat_audit():
        """数值来源自检：同一项数值出现在两处就报出来。

        · 同伴的 hp/mp/atk/def 只能写在 normal_battle，名录里再写一份就是两套数；
        · 道具的回复量 / 售价只能写在 items.json（界面上的文字也从那里取）。"""
        problems = []
        for cid in roster_all_ids():
            cfg = roster_conf(cid)
            for key in ("level", "base_stats"):
                if key in cfg:
                    problems.append("%s 的 roster.%s 是第二套数值来源（等级跟主角、面板取 normal_battle）" % (cid, key))
            for key in ("hp", "mp", "atk", "def"):
                if key in (cfg.get("extra_stats") or {}):
                    problems.append("%s 的 roster.extra_stats 里又写了 %s：这四项只在 normal_battle 里写一次" % (cid, key))
        for iid, it in (ITEM_BY_ID or {}).items():
            if it.get("category") == "consumable" and it.get("apply") and not it.get("price"):
                problems.append("道具 %s 是消耗品却没写 price（售价只能来自 items.json）" % iid)
        return problems

    store.stat_audit_problems = stat_audit()
    if store.stat_audit_problems:
        print("[stats] 数值来源自检发现问题：")
        for _p in store.stat_audit_problems:
            print("  - " + _p)
