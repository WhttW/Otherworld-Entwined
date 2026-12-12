# 15_bag.rpy —— 行囊（背包）数据层
#
# 分工：
#   · 消耗品 / 材料 / 任务品的主数据在 game/data/items.json（加一条就多一件道具）；
#   · 装备不在这里：装备主数据在 data/equipment.json，实物是 equipment_bag 里的实例
#     （见 13_roster.rpy）。行囊把两类东西摊平成同一种「条目」，界面只认条目。
#   · 分类页、稀有度配色、排序方式属于固定规则，写死在本文件。
#
# 条目（entry）字段：
#   key        界面选中用的唯一键：道具 "i:<id>"，装备 "e:<uid>"
#   kind       item / equip
#   name       显示名
#   category   all 之外的分类：consumable / material / quest / equipment
#   rarity     N / R / SR / SSR（与装备品级共用一套配色）
#   effects    [(标签, 数值), ...]，详情页的「属性与效果明细」
#   qty        持有数量（装备恒为 1）
#   worn_by    装备当前穿戴者 cid（没人穿为 None）
#   bound      角色自带的初始配装（仅用于来源标注；和掉落装备一样常驻行囊）

init -95 python:
    import json as _bag_json

    def _items_load():
        with renpy.file("data/items.json") as fh:
            return _bag_json.loads(fh.read().decode("utf-8"))

    _ITEM_DATA = _items_load()

    # ---- 固定规则：分类页（顺序即界面上的顺序）----
    ITEM_CATEGORIES = [
        ("all", "全部"),
        ("consumable", "消耗品"),
        ("equipment", "装备"),
        ("material", "材料"),
        ("quest", "任务"),
    ]
    ITEM_CAT_LABEL = dict(ITEM_CATEGORIES)
    ITEM_CAT_ORDER = [cid for cid, _label in ITEM_CATEGORIES]

    # ---- 固定规则：排序方式 ----
    BAG_SORTS = [
        ("default", "默认"),
        ("rarity", "稀有度"),
        ("qty", "数量"),
    ]

    # ---- 道具图鉴（JSON）----
    ITEM_DB = []
    for _it in _ITEM_DATA["items"]:
        ITEM_DB.append(dict(
            id=_it["id"],
            name=_it["name"],
            category=_it.get("category", "material"),
            rarity=_it.get("rarity", "N"),
            desc=_it.get("desc", ""),
            effects=[(e[0], e[1]) for e in (_it.get("effects") or [])],
            apply=dict(_it.get("apply") or {}),
            price=int(_it.get("price") or 0),
            giftable=bool(_it.get("giftable")),
            affection=int(_it.get("affection", 0) or 0),
            from_quest=_it.get("from_quest") or "",
        ))
    ITEM_BY_ID = dict((it["id"], it) for it in ITEM_DB)

    # 接取某个任务时自动入手的道具：{任务 id: {道具 id: 数量}}
    ITEM_QUEST_GIFTS = {}
    for _it in ITEM_DB:
        if _it["from_quest"]:
            ITEM_QUEST_GIFTS.setdefault(_it["from_quest"], {})[_it["id"]] = 1

    def item_get(iid):
        return ITEM_BY_ID.get(iid)

    def build_item_info():
        """item_info 兼容层：{道具 id: (名字, 描述)}。
        原来写死在 02_player_data.rpy 里的那张表，现在直接从 items.json 生成，
        任务日志、掉落播报读到的名字与行囊里看到的永远是同一份。"""
        return dict((it["id"], (it["name"], it["desc"])) for it in ITEM_DB)

    def item_cat_rank(cat):
        try:
            return ITEM_CAT_ORDER.index(cat)
        except ValueError:
            return len(ITEM_CAT_ORDER)

    # ---- 条目构造 ----

    def _item_fallback(iid):
        """items.json 里没登记的道具（老存档 / 掉落表写错）也不吞掉"""
        return dict(id=iid, name=iid, category="material", rarity="N", desc="",
                    effects=[], apply={}, giftable=False, affection=0, from_quest="")

    def _item_summary(it):
        """列表里的一行摘要，取前两条效果"""
        bits = ["%s %s" % (label, value) for label, value in it["effects"][:2]]
        return "，".join(bits) or it["desc"]

    def _equip_effects(view):
        """装备的属性明细：有数值的 7 项属性 + 槽位 + 品级"""
        out = []
        for key, name, _short, unit in ROSTER_STATS:
            val = view["stats"].get(key, 0)
            if val:
                out.append((name, "%+d%s" % (val, unit)))
        out.append(("装备槽位", equip_slot_label(view["slot"])))
        out.append(("品级", view["qname"]))
        return out

    def bag_worn_map():
        """uid -> 穿戴者 cid。先遍历配装（顺带把初始配装落成实例），再扫仓库，
        这样不会在遍历 equipment_bag 的过程中往里添东西。"""
        out = {}
        for cid in roster_ids():
            eq = roster_equipped(cid)
            for slot, _label in ROSTER_SLOTS:
                uid = eq.get(slot)
                if uid:
                    out[uid] = cid
        return out

    def bag_entries():
        """行囊里真实持有的东西：仓库里有数量的道具 + 所有装备实例（含初始配装与正穿着的）。"""
        rows = []
        for iid in list(inventory.keys()):
            cnt = int(inventory.get(iid, 0) or 0)
            if cnt <= 0:
                continue
            it = ITEM_BY_ID.get(iid) or _item_fallback(iid)
            rows.append(dict(
                key="i:" + iid, kind="item", item=iid,
                name=it["name"], category=it["category"], rarity=it["rarity"],
                qcolor=equip_qcolor(it["rarity"]), qname=equip_qname(it["rarity"]),
                desc=it["desc"], effects=list(it["effects"]),
                qty=cnt, slot="", worn_by=None, bound=False, stats={},
                summary=_item_summary(it),
                giftable=it["giftable"], usable=bool(it["apply"]),
                apply=dict(it["apply"]),
            ))

        worn = bag_worn_map()
        for inst in list(equipment_bag):
            view = equip_view(inst)
            if not view:
                continue
            owner = worn.get(view["uid"])
            rows.append(dict(
                key="e:" + view["uid"], kind="equip", item=view["item"], uid=view["uid"],
                name=view["name"], category="equipment", rarity=view["quality"],
                qcolor=view["qcolor"], qname=view["qname"], desc=view["desc"],
                effects=_equip_effects(view), qty=1, slot=view["slot"],
                worn_by=owner, bound=view["bound"], stats=dict(view["stats"]),
                summary=roster_stat_line(view["stats"]),
                giftable=False, usable=False, apply={},
            ))
        return rows

    def bag_entry_get(key):
        for row in bag_entries():
            if row["key"] == key:
                return row
        return None

    def bag_filter(cat="all", query="", sort="default"):
        """分类 + 搜索 + 排序。搜索只按名字匹配，空词等于不过滤。"""
        rows = bag_entries()
        if cat and cat != "all":
            rows = [r for r in rows if r["category"] == cat]
        word = (query or "").strip().lower()
        if word:
            rows = [r for r in rows if word in r["name"].lower()]
        if sort == "rarity":
            rows.sort(key=lambda r: (-equip_qrank(r["rarity"]), r["name"]))
        elif sort == "qty":
            rows.sort(key=lambda r: (-r["qty"], -equip_qrank(r["rarity"]), r["name"]))
        else:
            rows.sort(key=lambda r: (item_cat_rank(r["category"]),
                                     -equip_qrank(r["rarity"]), r["name"]))
        return rows

    def bag_count():
        return len(bag_entries())

    # ---- 操作 ----

    def bag_consume(iid, cnt=1):
        left = int(inventory.get(iid, 0) or 0) - cnt
        if left > 0:
            inventory[iid] = left
        else:
            inventory.pop(iid, None)

    def bag_targets(mode="use", slot=None):
        """使用 / 赠予 / 穿戴 的对象：主角（仅使用）+ 已入队同伴"""
        out = []
        if mode == "use":
            out.append(dict(
                id="player", name="主角", title="Lv.%d" % player.level,
                line="HP %d/%d　MP %d/%d" % (player.hp, player.max_hp, player.mp, player.max_mp),
                note="", ok=True,
            ))
        for cid in [c for c in recruited_npcs if c in npc_db][:4]:
            npc = npc_db[cid]
            nb_sync_ally(npc)
            note = ""
            if mode == "equip" and slot:
                cur = roster_item(cid, slot)
                note = "当前：" + (cur["name"] if cur else "未装备")
            out.append(dict(
                id=cid, name=npc.name, title=char_roster(cid).get("title", ""),
                line="HP %d/%d　MP %d/%d　好感 %d" % (
                    npc.bt_hp, npc.bt_max_hp, npc.bt_mp, npc.bt_max_mp, npc.affection),
                note=note, ok=True,
            ))
        return out

    def bag_use_on(key, tid):
        """对某个目标使用道具，返回一行提示文本"""
        row = bag_entry_get(key)
        if not row or row["kind"] != "item":
            return "这东西没法用。"
        apply = row.get("apply") or {}
        if not apply:
            return "「%s」现在派不上用场。" % row["name"]

        gains = []
        if tid == "player":
            who = "主角"
            if apply.get("hp"):
                d = min(player.max_hp - player.hp, int(apply["hp"]))
                if d > 0:
                    player.hp += d
                    gains.append("HP +%d" % d)
            if apply.get("mp"):
                d = min(player.max_mp - player.mp, int(apply["mp"]))
                if d > 0:
                    player.mp += d
                    gains.append("MP +%d" % d)
        else:
            npc = npc_db.get(tid)
            if npc is None or not roster_recruited(tid):
                return "她还没入队。"
            nb_sync_ally(npc)
            who = npc.name
            if apply.get("hp"):
                d = min(npc.bt_max_hp - npc.bt_hp, int(apply["hp"]))
                if d > 0:
                    npc.bt_hp += d
                    gains.append("HP +%d" % d)
            if apply.get("mp"):
                d = min(npc.bt_max_mp - npc.bt_mp, int(apply["mp"]))
                if d > 0:
                    npc.bt_mp += d
                    gains.append("MP +%d" % d)

        if not gains:
            return "%s 的 HP / MP 都是满的，先把药收着。" % who
        bag_consume(row["item"], 1)
        return "对 %s 用了「%s」（%s）" % (who, row["name"], "，".join(gains))

    def bag_gift_to(key, tid):
        """把可赠予材料送给同伴，返回提示文本"""
        row = bag_entry_get(key)
        if not row or row["kind"] != "item" or not row.get("giftable"):
            return "这东西送不出手。"
        npc = npc_db.get(tid)
        if npc is None or not roster_recruited(tid):
            return "她还没入队，先把东西收着。"
        gain = ITEM_BY_ID.get(row["item"], {}).get("affection") or 0
        before = npc.affection
        npc.affection = min(100, before + gain)
        bag_consume(row["item"], 1)
        return "把「%s」送给了 %s（好感度 +%d）" % (row["name"], npc.name, npc.affection - before)

    def bag_equip_to(key, tid):
        """给同伴穿上这件装备，返回提示文本"""
        row = bag_entry_get(key)
        if not row or row["kind"] != "equip":
            return ""
        if not roster_recruited(tid):
            return "她还没入队，穿不了。"
        prev = row.get("worn_by")
        moved = ""
        if prev and prev != tid:
            roster_unequip(prev, row["slot"])
            moved = "（从 %s 处换下）" % char_name(prev)
        roster_equip_item(tid, row["uid"])
        return "已为 %s 换上「%s」%s" % (char_name(tid), row["name"], moved)

    def bag_unequip_uid(key):
        row = bag_entry_get(key)
        if not row or row["kind"] != "equip":
            return ""
        cid = row.get("worn_by")
        if not cid:
            return "这件装备现在没人在穿。"
        roster_unequip(cid, row["slot"])
        return "已从 %s 身上卸下「%s」" % (char_name(cid), row["name"])

    def bag_do(mode, key, tid=None):
        """界面动作分发：算完把结果写进 bag_msg，再让界面重画一次。
        必须返回 None —— Function 动作返回非 None 会直接结束 call screen。"""
        if mode == "use":
            store.bag_msg = bag_use_on(key, tid)
        elif mode == "gift":
            store.bag_msg = bag_gift_to(key, tid)
        elif mode == "equip":
            store.bag_msg = bag_equip_to(key, tid)
        elif mode == "unequip":
            store.bag_msg = bag_unequip_uid(key)
        renpy.restart_interaction()


# 行囊底部那一行操作提示：由 bag_do() 写入
default bag_msg = ""


init 10 python:

    def item_audit():
        """道具来源自检：任务目标、任务奖励、商店货架、初始背包引用的道具
        必须都在 data/items.json 里 —— 道具只能从 JSON 来，代码里不许凭空写 id。

        返回问题列表，空列表 = 道具系统没有任何「凭空创造」。"""
        problems = []
        # 初始背包（default 变量在 init 之后才建，所以用 getattr 兜一下）
        inv = getattr(store, "inventory", None) or {}
        for iid in inv:
            if iid not in ITEM_BY_ID:
                problems.append("初始背包里有 items.json 没登记的道具：%s" % iid)
        # 任务目标与奖励
        for q in QUEST_DB:
            for obj in (q.objectives or []):
                if obj.get("kind") == "item" and obj.get("target") not in ITEM_BY_ID:
                    problems.append("任务「%s」的目标引用了不存在的道具：%s"
                                    % (q.id, obj.get("target")))
            for iid in ((q.reward or {}).get("items") or {}):
                if iid not in ITEM_BY_ID:
                    problems.append("任务「%s」的奖励引用了不存在的道具：%s" % (q.id, iid))
        # 商店货架（08_village_events.rpy 目前只卖治疗药水，id 同样要在 JSON 里）
        for iid in (getattr(store, "SHOP_STOCK_IDS", None) or []):
            if iid not in ITEM_BY_ID:
                problems.append("商店货架里有 items.json 没登记的道具：%s" % iid)
        if "potion" not in ITEM_BY_ID:
            problems.append("杂货铺卖的治疗药水在 items.json 里不存在（id=potion）")
        return problems

    store.item_audit_problems = item_audit()
    if store.item_audit_problems:
        print("[items] 道具数据自检发现问题：")
        for _p in store.item_audit_problems:
            print("  - " + _p)
