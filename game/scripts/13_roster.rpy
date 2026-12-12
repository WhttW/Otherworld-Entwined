# 13_roster.rpy —— 冒险者名录的数据层（配装状态 + 装备实例仓库）
#
# 装备主数据在 data/equipment.json（00_equipment.rpy 加载），
# 角色默认配装写在 characters/<id>/character.rpy 的 roster.default_equip 里（值是装备模板 id）。
#
# 实例制：每次掉落都是 equipment_bag 里的一条 {uid, item, quality}，
# roster_equip[cid][slot] 存的是 uid。默认配装会生成 uid 稳定的 "def_<cid>_<slot>" 实例，
# 所以老存档里直接存模板 id 的情况也能平滑迁移，不会丢配装。

init python:

    # ---- 装备实例仓库 ----

    def equip_find(uid):
        if not uid:
            return None
        for inst in equipment_bag:
            if inst["uid"] == uid:
                return inst
        return None

    def equip_new_instance(iid, quality=None, uid=None, source="", bound=False):
        """入库一件装备实例；同 uid 已存在时直接复用（默认配装反复调用不会翻倍）

        **装备只能来自 data/equipment.json**：`iid` 没登记就返回 None，什么都不生成。
        `quality` 也只会落在 N/R/SR/SSR 里，写错就退回该装备的设计档位。

        bound=True 只表示「角色自带的初始装备」，用途仅是界面上的来源标注。
        它和掉落装备一样是真实存在的实例：卸下后照样留在仓库 / 行囊里，
        绝不会因为不在身上就查不到。"""
        item = equip_get(iid)
        if not item:
            return None
        if uid and equip_find(uid):
            return equip_find(uid)
        if not uid:
            store.equipment_seq += 1
            uid = "eq_%04d" % store.equipment_seq
        if quality not in EQUIP_QUALITIES:
            quality = item["tier"]
        inst = dict(uid=uid, item=iid, quality=quality,
                    source=source, bound=bool(bound))
        equipment_bag.append(inst)
        return inst

    def equip_view(inst):
        """把实例摊成界面用的扁平字典：名字/槽位/品级/实算数值"""
        if not inst:
            return None
        item = equip_get(inst.get("item"))
        if not item:
            return None
        q = equip_quality(inst.get("quality"))
        # 老存档里的初始配装实例没有 bound 字段，按 source 兼容识别
        bound = bool(inst.get("bound")) or inst.get("source") in ("初始配装", "旧存档")
        return dict(
            uid=inst["uid"], item=item["id"], name=item["name"], slot=item["slot"],
            desc=item["desc"], tier=item["tier"],
            quality=q["id"], qname=q["name"], qcolor=q["color"],
            stats=equip_instance_stats(item["id"], q["id"]),
            source=inst.get("source", ""), bound=bound,
        )

    def equip_drop_add(iid, quality, source=""):
        """掉落入库，返回界面视图；JSON 里没有的 id 不会入库（返回 None）"""
        return equip_view(equip_new_instance(iid, quality, source=source))

    def equip_roll_battle_drops(enemies):
        """战斗胜利后逐只怪掷装备掉落（素材掉落仍走 nb_roll_drops）。
        掷出来的 id 一律以 equipment.json 为准，无效的一条都不进结算播报。"""
        got = []
        for foe in enemies:
            roll = equip_roll_drop(foe.name)
            if not roll or not equip_exists(roll[0]):
                continue
            view = equip_drop_add(roll[0], roll[1], source=foe.name)
            if view:
                got.append(view)
        return got

    def equip_seed_defaults():
        """把已入队同伴的默认配装落成实例（uid 固定，重复调用无副作用）。
        未入队的角色不会凭空生成装备。"""
        for cid in roster_all_ids():
            if roster_recruited(cid):
                roster_equipped(cid)

    def equip_audit(include_runtime=True):
        """装备来源自检：凡是被引用到的装备 id，必须都在 data/equipment.json 里。

        查三处：角色表 `roster.default_equip`、怪物掉落池（monsters.json 生成）、
        以及存档里已有的实例（老存档可能引用了后来被删掉的 item）。
        返回问题描述列表 —— 空列表就说明整个装备系统里没有任何「凭空创造」的装备。"""
        problems = []
        slot_keys = [slot for slot, _label in ROSTER_SLOTS]
        for cid in roster_all_ids():
            de = roster_conf(cid).get("default_equip") or {}
            for slot, iid in de.items():
                if slot not in slot_keys:
                    problems.append("%s 的默认配装写了未知槽位：%s" % (cid, slot))
                elif not equip_exists(iid):
                    problems.append("%s 的 %s 槽位引用了不存在的装备：%s" % (cid, slot, iid))
        for foe in sorted(EQUIP_DROP_POOLS):
            pool = EQUIP_DROP_POOLS[foe] or {}
            for iid in (pool.get("items") or []):
                if not equip_exists(iid):
                    problems.append("怪物「%s」的掉落池引用了不存在的装备：%s" % (foe, iid))
            for qid in (pool.get("weights") or {}):
                if qid not in EQUIP_QUALITIES:
                    problems.append("怪物「%s」的掉落权重写了未知品级：%s" % (foe, qid))
        if include_runtime:
            for inst in equipment_bag:
                if not equip_exists(inst.get("item")):
                    problems.append("存档里的装备实例 %s 指向不存在的装备：%s"
                                    % (inst.get("uid"), inst.get("item")))
        return problems

    # ---- 角色配置与配装 ----

    def roster_conf(cid):
        return char_roster(cid)

    def roster_default_of(cid):
        de = roster_conf(cid).get("default_equip") or {}
        return dict((slot, de.get(slot)) for slot, _label in ROSTER_SLOTS)

    def _equip_default_uid(cid, slot):
        """默认配装实例的固定 uid，顺便保证实例存在（标记为「初始配装」来源）。
        角色表里写了一个 equipment.json 没有的 id 时返回 None：槽位保持空，
        不会拿模板 id 当装备、也不会凭空造一件出来。"""
        iid = roster_default_of(cid).get(slot)
        if not equip_exists(iid):
            return None
        uid = "def_%s_%s" % (cid, slot)
        if not equip_find(uid):
            if not equip_new_instance(iid, uid=uid, source="初始配装", bound=True):
                return None
        return uid

    def roster_equipped(cid):
        """当前配装 {slot: uid}。

        第一次访问时按角色默认配装初始化 —— 也就是「入队默认穿戴」。
        之后槽位里的值就是权威状态（None 表示这个槽位被她自己卸下了），
        不再每次访问都补默认装备，否则「卸下」会立刻被默认配装顶回去。
        未入队的角色不生成任何初始装备。"""
        if cid not in roster_equip:
            if roster_recruited(cid):
                roster_equip[cid] = dict((slot, _equip_default_uid(cid, slot))
                                         for slot, _label in ROSTER_SLOTS)
            else:
                roster_equip[cid] = dict((slot, None) for slot, _label in ROSTER_SLOTS)
        eq = roster_equip[cid]
        for slot, _label in ROSTER_SLOTS:
            val = eq.get(slot)
            if not val or equip_find(val):
                continue                       # 空槽 / 已经是有效实例
            if equip_get(val):
                # 老存档：槽里存的是装备模板 id，转成一件实例保留原本的配装
                uid = "old_%s_%s" % (cid, slot)
                inst = equip_find(uid) or equip_new_instance(val, uid=uid, source="旧存档", bound=True)
                eq[slot] = uid if inst else None
                continue
            eq[slot] = None                    # 指到不存在的实例：清空，而不是凭空补默认
        return eq

    def _roster_power(st):
        return int(round(sum(st[k] * ROSTER_POWER_W[k] for k in st)))

    # 战斗里用不到的三个展示属性（没有成长曲线，写在角色表的 roster.extra_stats）
    ROSTER_EXTRA_STATS = ("spd", "crit", "endurance")

    def roster_level(cid):
        """同伴等级 —— 转调数值总入口（跟主角同级），名录 / 状态页显示的是同一个数"""
        return ally_level(cid)

    def roster_stats(cid):
        """综合属性 —— 转调数值总入口的 ally_total() / equip_bonus()。

        名录、状态页、普通战斗面板用的是同一份计算结果，
        所以不会再出现「名录一套、战斗一套」"""
        total = ally_total(cid)
        bonus = equip_bonus(cid)
        return dict(total=total, bonus=bonus,
                    power=_roster_power(total), equip_power=_roster_power(bonus))

    def roster_item(cid, slot):
        return equip_view(equip_find(roster_equipped(cid).get(slot)))

    def roster_delta(cid, uid):
        """换上某件实例后的属性差值（和该槽位当前装备比）"""
        it = equip_view(equip_find(uid))
        if not it:
            return {}
        cur = roster_item(cid, it["slot"])
        cs = cur["stats"] if cur else {}
        return dict((key, it["stats"].get(key, 0) - cs.get(key, 0))
                    for key, _n, _s, _u in ROSTER_STATS)

    def roster_equip_item(cid, uid):
        it = equip_view(equip_find(uid))
        if it:
            roster_equipped(cid)[it["slot"]] = uid
            renpy.restart_interaction()
        # 必须返回 None：Function 动作返回非 None 会直接结束 call screen

    def roster_unequip(cid, slot):
        roster_equipped(cid)[slot] = None
        renpy.restart_interaction()

    def roster_reset(cid):
        """恢复默认配装：只穿回角色表里登记过、且 equipment.json 里真实存在的装备；
        没有默认配装的槽位保持原样，不凭空补东西。"""
        eq = roster_equipped(cid)
        for slot, _label in ROSTER_SLOTS:
            uid = _equip_default_uid(cid, slot)
            if uid:
                eq[slot] = uid
        renpy.restart_interaction()

    def roster_reset_all():
        for cid in roster_ids():
            roster_reset(cid)

    def roster_join(cid, affection_bonus=0):
        """对话入队：登记运行时状态 + 队伍名单，并把角色表里的初始装备默认穿上。
        特殊战斗不再是收服条件，只是入队之后的奖励关。"""
        entry = npc_db.get(cid) if isinstance(npc_db, dict) else None
        if entry is not None:
            entry.is_recruited = True
            if affection_bonus:
                entry.affection = min(100, entry.affection + int(affection_bonus))
        if cid not in recruited_npcs and len(recruited_npcs) < 4:
            recruited_npcs.append(cid)
        roster_equip.pop(cid, None)     # 重新按默认配装初始化，保证入队即穿戴
        roster_reset(cid)
        renpy.restart_interaction()

    # ---- 名录状态：只认运行时状态，角色表里的 starting 只是初始值 ----

    def roster_recruited(cid):
        """是否真的入队：运行时 npc_db 是唯一真相。
        角色表里的 starting 只表示「开局就在队里」，由 build_npc_db() 落到运行时；
        这样名录不会再出现「显示已入队、战斗却当没同伴」的错位。"""
        entry = npc_db.get(cid) if isinstance(npc_db, dict) else None
        if entry is not None:
            return bool(entry.is_recruited)
        return bool(roster_conf(cid).get("starting"))

    def roster_affection(cid):
        cfg = roster_conf(cid)
        entry = npc_db.get(cid) if isinstance(npc_db, dict) else None
        if entry is not None:
            return entry.affection
        return cfg.get("affection", 0)

    def roster_charm(cid):
        """该角色的奖励关进度（0~HB_CHARM_MAX）：每个同伴各记各的，未入队恒为 0"""
        if not roster_recruited(cid):
            return 0
        return hb_charm_by.get(cid, 0)

    # ---- 仓库 ----

    def roster_inventory(slot="all"):
        """角色能看到的全部装备：身上穿着的、换下来的、初始配装、战斗掉落，
        只要实例还在就一定会列出来（正穿着的由界面标「已穿戴」）。
        品级从高到低，同品级按槽位与名字。"""
        views = [equip_view(inst) for inst in equipment_bag]
        views = [v for v in views if v and (slot == "all" or v["slot"] == slot)]
        views.sort(key=lambda v: (-equip_qrank(v["quality"]), v["slot"], v["name"]))
        return views

    def equip_is_equipped(cid, uid):
        eq = roster_equipped(cid)
        return bool(uid) and uid in [eq.get(slot) for slot, _label in ROSTER_SLOTS]

    def roster_stat_line(st):
        """装备属性的一行摘要，零值不显示"""
        bits = []
        for key, _name, short, unit in ROSTER_STATS:
            v = st.get(key, 0)
            if v:
                bits.append("%s %+d%s" % (short, v, unit))
        return "  ".join(bits)


# 配装状态：cid -> {slot: 装备实例 uid}；空字典由 roster_equipped() 按需补默认值
default roster_equip = {}

# 装备仓库：每件掉落都是独立实例 {uid, item, quality, source}
default equipment_bag = []

# 实例 uid 序号，只增不减
default equipment_seq = 0


init 10 python:
    # 启动自检：角色默认配装 / 怪物掉落池引用了 equipment.json 里没有的装备时，
    # 只在日志里报出来（不拦启动），并留一份给测试断言。
    store.equip_audit_problems = equip_audit(include_runtime=False)
    if store.equip_audit_problems:
        print("[equipment] 装备数据自检发现问题：")
        for _p in store.equip_audit_problems:
            print("  - " + _p)

    def roster_audit():
        """等级 / 属性的唯一来源自检。

        同伴等级跟主角走、战斗面板来自 normal_battle —— 角色表里再写一份
        roster.level / roster.base_stats 就会变成第二套数（名录 Lv.12、战斗 Lv.1 这种），
        所以只要出现这两个键就报出来。"""
        problems = []
        for cid in roster_all_ids():
            cfg = roster_conf(cid)
            if "level" in cfg:
                problems.append("%s 的 roster.level 已废弃（等级跟主角走），请删掉这个键" % cid)
            if "base_stats" in cfg:
                problems.append("%s 的 roster.base_stats 已废弃：hp/mp/atk/def 取 normal_battle，"
                                "其余写 roster.extra_stats" % cid)
            extra = cfg.get("extra_stats") or {}
            for key in extra:
                if key not in ROSTER_EXTRA_STATS:
                    problems.append("%s 的 roster.extra_stats 写了未知属性：%s（只允许 %s）"
                                    % (cid, key, " / ".join(ROSTER_EXTRA_STATS)))
            if not extra:
                problems.append("%s 没写 roster.extra_stats（spd/crit/endurance 会显示 0）" % cid)
            nb = char_nb(cid)
            for key in ("max_hp", "max_mp", "atk", "def_"):
                if not nb.get(key):
                    problems.append("%s 的 normal_battle.%s 没写（战斗面板与名录都会缺这一项）"
                                    % (cid, key))
        return problems

    store.roster_audit_problems = roster_audit()
    if store.roster_audit_problems:
        print("[roster] 角色等级 / 属性自检发现问题：")
        for _p in store.roster_audit_problems:
            print("  - " + _p)
