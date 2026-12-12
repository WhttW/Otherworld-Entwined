# 00_skills.rpy —— 技能主数据（data/skills.json）
#
# 分工（和装备一样，只有一处来源）：
#   · data/skills.json 放**全部技能数据**：id / 名字 / 类型 / 消耗 / 数值 / 描述；
#   · 角色表只写 id：normal_battle.skills = ["sk_herb_throw", ...]，
#     special = "sp_nature_revival"，assist_skill = "as_starlight_heal"；
#     特殊战斗写 h_battle.binds = [{"skill": "hb_xxx", "videos": [...], "cast_lines": [...]}]
#     —— 角色独有的只有「用哪支动画、说什么台词」，技能本身绝不在角色文件里定义。
#
# 这样技能改数值只改 JSON 一处，所有引用它的角色一起变；
# 也不会出现「某个角色偷偷带了一招 JSON 里没有的技能」。
# 启动自检见文件末尾的 init 10：角色表里写了不存在的 id、或内联定义了技能，会在日志里报出来。

init -96 python:

    import json as _sk_json

    def _skills_load():
        with renpy.file("data/skills.json") as fh:
            return _sk_json.loads(fh.read().decode("utf-8"))

    _SKILL_DATA = _skills_load()

    # ---- 固定规则：技能类型（数据里写 kind，界面文案由这里给）----
    NB_SKILL_KIND_LABEL = dict(attack="单体攻击", heal="单体回复", shield="护盾减伤")
    HB_KIND_NAME = {"solo": "单向挑逗", "dual": "双向交融"}

    # 普通战斗技能允许的字段（数据写错字段名时能在自检里指出来）
    _NB_SKILL_FIELDS = dict(attack=("power",), heal=("heal",), shield=("heal",))

    def _skills_index(rows, extra=()):
        """把 JSON 数组摊成 {id: 数据}。

        注意：Ren'Py 的 store 里 `dict` 指向 RevertableDict，所以 JSON 读出来的普通 dict
        用 isinstance(row, dict) 判断会全被判成 False（曾经整张技能表因此变空）。
        这里改成鸭子类型判断，不依赖 dict 的具体类型。"""
        out = {}
        for row in rows or []:
            if not hasattr(row, "get") or not row.get("id"):
                continue
            d = dict(row)
            for key in extra:
                d.setdefault(key, 0)
            out[d["id"]] = d
        return out

    NB_SKILLS = _skills_index(_SKILL_DATA.get("nb_skills"))
    NB_SPECIALS = _skills_index(_SKILL_DATA.get("nb_specials"))
    NB_ASSISTS = _skills_index(_SKILL_DATA.get("nb_assists"))
    HB_SKILLS = _skills_index(_SKILL_DATA.get("hb_skills"),
                              ("player_ejac_burst", "self_sat_burst",
                               "tick_ejac", "tick_sat", "is_mutual"))

    # 四个池子合并成一张总表：只用来做「这个 id 存不存在」的判定
    SKILL_BY_ID = {}
    for _pool in (NB_SKILLS, NB_SPECIALS, NB_ASSISTS, HB_SKILLS):
        for _sid, _row in _pool.items():
            SKILL_BY_ID.setdefault(_sid, _row)

    def nb_skill(sid):
        """普通战斗 MP 技；不在 JSON 里就是 None（调用方一律当「没有这招」处理）"""
        return NB_SKILLS.get(sid) if isinstance(sid, str) else None

    def nb_special(sid):
        """S技（CP 奥义）"""
        return NB_SPECIALS.get(sid) if isinstance(sid, str) else None

    def nb_assist(sid):
        """助战技"""
        return NB_ASSISTS.get(sid) if isinstance(sid, str) else None

    def hb_skill_def(sid):
        """特殊战斗招式的数据（名字不能叫 hb_skill —— 那是 04_h_battle 里记录当前招式的变量）"""
        return HB_SKILLS.get(sid) if isinstance(sid, str) else None

    def skill_exists(sid):
        return bool(sid) and isinstance(sid, str) and sid in SKILL_BY_ID

    def skill_kind_label(sk):
        return NB_SKILL_KIND_LABEL.get(sk.get("kind"), "技能")


init 10 python:

    def skill_audit():
        """技能来源自检：角色表里的每个技能 id 都必须在 data/skills.json 里。

        查这些：
          · normal_battle.skills / special / assist_skill 是不是**字符串 id**（写 dict 就是内联定义，直接报错）；
          · h_battle.opening_skill / binds[].skill 是否登记过、是否真的绑在这名角色身上；
          · JSON 自己的字段是否齐全（attack 要有 power，heal/shield 要有 heal）。
        返回问题列表，空列表 = 整个技能系统没有任何「凭空创造」。"""
        problems = []

        for sid, sk in sorted(NB_SKILLS.items()):
            kind = sk.get("kind")
            if kind not in NB_SKILL_KIND_LABEL:
                problems.append("技能 %s 的 kind 写了未知类型：%s" % (sid, kind))
                continue
            for field in _NB_SKILL_FIELDS[kind]:
                if not sk.get(field):
                    problems.append("技能 %s 是 %s 类型，但没写 %s" % (sid, kind, field))

        seen = {}
        for pool_name, pool in (("普通技能", NB_SKILLS), ("S技", NB_SPECIALS),
                                ("助战技", NB_ASSISTS), ("特殊战斗", HB_SKILLS)):
            for sid in pool:
                if sid in seen:
                    problems.append("技能 id 重复：%s（%s 与 %s）" % (sid, seen[sid], pool_name))
                seen[sid] = pool_name

        for cid in CHAR_ORDER:
            nb = char_nb(cid)
            raw = nb.get("skills") or []
            if not isinstance(raw, (list, tuple)):
                raw = [raw]
            for item in raw:
                if not isinstance(item, str):
                    problems.append("%s 的普通技能写成了内联定义（%s）：角色只能写 skills.json 里的 id"
                                    % (cid, getattr(item, "get", lambda *a: None)("id") or item))
                elif not nb_skill(item):
                    problems.append("%s 的普通技能引用了不存在的 id：%s" % (cid, item))

            sp = nb.get("special")
            if sp:
                if not isinstance(sp, str):
                    problems.append("%s 的 S技写成了内联定义：角色只能写 skills.json 里的 id" % cid)
                elif not nb_special(sp):
                    problems.append("%s 的 S技引用了不存在的 id：%s" % (cid, sp))

            asst = nb.get("assist_skill")
            if asst:
                if not isinstance(asst, str):
                    problems.append("%s 的助战技写成了内联定义：角色只能写 skills.json 里的 id" % cid)
                elif not nb_assist(asst):
                    problems.append("%s 的助战技引用了不存在的 id：%s" % (cid, asst))

            hb = char_h(cid)
            if hb.get("skills") and not hb.get("binds"):
                problems.append("%s 的特殊战斗招式还是内联写法，应改成 binds（只写 skill id + 素材/台词）" % cid)
            binds = hb.get("binds") or []
            bound = []
            for b in binds:
                if not hasattr(b, "get"):
                    problems.append("%s 的 h_battle.binds 里有非字典条目：%r" % (cid, b))
                    continue
                sid = b.get("skill")
                if not hb_skill_def(sid):
                    problems.append("%s 的特殊战斗招式引用了不存在的 id：%s" % (cid, sid))
                elif sid in bound:
                    problems.append("%s 的 binds 里重复绑定了同一招：%s" % (cid, sid))
                else:
                    bound.append(sid)
                if not (b.get("videos") or []):
                    problems.append("%s 的招式 %s 没挂动画（videos 为空）" % (cid, sid))
            opener = hb.get("opening_skill")
            if opener and opener not in bound:
                problems.append("%s 的 opening_skill「%s」不在这名角色的 binds 里" % (cid, opener))
            if binds and not opener:
                problems.append("%s 配了特殊战斗招式，但没写 opening_skill" % cid)
        return problems

    store.skill_audit_problems = skill_audit()
    if store.skill_audit_problems:
        print("[skills] 技能数据自检发现问题：")
        for _p in store.skill_audit_problems:
            print("  - " + _p)
