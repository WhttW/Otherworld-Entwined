# 00_monsters.rpy —— 怪物图鉴数据层（game/data/monsters.json）
#
# 设计要点：
#   1. 怪物的基准数值、出现区域、立绘、素材与装备掉落全部写在 data/monsters.json。
#      加怪只需往 monsters 数组里加一条，战斗表与掉落自动生效，脚本不用改。
#   2. drops.materials 是背包素材（道具 id + 概率），drops.equipment 是装备
#      （装备 id 池 + 掉落概率 + 品级权重）——「掉什么」跟着怪物走，
#      装备表只负责装备本身长什么样、值多少。
#   3. 没配 drops 的怪（包括测试里的临时木桩）统一回落到 default_drops，
#      所以造一个只活在测试里的敌人也不会因为没有掉落表而报错。

init -95 python:
    import json as _monster_json

    def _monsters_load():
        with renpy.file("data/monsters.json") as fh:
            return _monster_json.loads(fh.read().decode("utf-8"))

    _MONSTER_DATA = _monsters_load()

    # 统一成脚本里好用的形状（def 是保留字，键名用 def_）
    MONSTER_DB = []
    for _m in _MONSTER_DATA["monsters"]:
        MONSTER_DB.append(dict(
            id=_m["id"],
            name=_m["name"],
            area=_m.get("area", "forest"),
            lv=int(_m.get("lv", 1)),
            hp=int(_m["hp"]),
            atk=int(_m["atk"]),
            def_=int(_m.get("def", 0)),
            exp=int(_m.get("exp", 0)),
            gold=int(_m.get("gold", 0)),
            sprite=_m.get("sprite", "char_slime"),
            sprite_battle=_m.get("sprite_battle"),
            desc=_m.get("desc", ""),
            drops=_m.get("drops") or {},
        ))

    MONSTER_BY_NAME = dict((m["name"], m) for m in MONSTER_DB)
    MONSTER_BY_ID = dict((m["id"], m) for m in MONSTER_DB)
    MONSTER_DEFAULT_DROPS = _MONSTER_DATA.get("default_drops") or {}

    def monster_def(key):
        """按名字或 id 找怪物定义"""
        return MONSTER_BY_NAME.get(key) or MONSTER_BY_ID.get(key)

    def monster_drops(key):
        m = monster_def(key)
        if not m or not m.get("drops"):
            return MONSTER_DEFAULT_DROPS
        return m["drops"]

    def monster_material_drops(key):
        """素材掉落 [(道具 id, 概率), ...]"""
        mats = monster_drops(key).get("materials") or []
        return [(d["id"], float(d.get("chance", 0.0))) for d in mats]

    def monster_equipment_pool(key):
        """装备掉落池 {chance, items, weights}；没配就是空字典"""
        return monster_drops(key).get("equipment") or {}

    def monster_area_names(area):
        return [m["name"] for m in MONSTER_DB if m["area"] == area]

    # 掉落池运行视图：键 = 怪物名 / "__default__"。
    # 装备层掷掉落时直接查这张表，测试也可以临时替换某一项来固定结果。
    EQUIP_DROP_POOLS = {}
    for _m in MONSTER_DB:
        if _m["drops"].get("equipment"):
            EQUIP_DROP_POOLS[_m["name"]] = _m["drops"]["equipment"]
    if MONSTER_DEFAULT_DROPS.get("equipment"):
        EQUIP_DROP_POOLS["__default__"] = MONSTER_DEFAULT_DROPS["equipment"]
