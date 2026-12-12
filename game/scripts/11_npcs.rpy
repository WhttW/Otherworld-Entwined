# 11_npcs.rpy —— 村庄里怎么摆人
#
# 角色的名字、立绘、说话者、剧本入口都写在 game/characters/<id>/character.rpy 里。
# 本文件只做两件事：
#   1. 把注册表里的角色摊成「地点 → 站位列表」（NPC_PLACEMENT），村庄场景照着摆；
#   2. 提供摆位用的公共 transform（站立姿势、头顶任务标记的浮动）。
#
# 加一个村民：在 characters/ 下新建目录填 character.rpy 的 village.places，
# 这里不用改一行；要加新地点才需要动 scripts/06_village.rpy 的 VILLAGE 表。

init python:

    def build_npcs():
        """npc_id -> {name, short, tag, img, color}，兼容旧代码的 NPCS 结构"""
        out = {}
        for cid in CHAR_ORDER:
            c = CHARACTERS[cid]
            if not (c.get("village") or {}).get("places"):
                continue
            out[cid] = dict(
                name=c.get("name") or cid,
                short=c.get("short") or c.get("name") or cid,
                tag=c.get("speaker") or cid,
                img=char_image(cid, "portrait"),
                color=c.get("color") or "#e8c48a",
            )
        return out

    def build_npc_placement():
        """地点 -> 站在那儿的角色列表；x 是画面宽度上的比例位置"""
        out = {}
        for cid in CHAR_ORDER:
            c = CHARACTERS[cid]
            v = c.get("village") or {}
            portrait = char_image(cid, "portrait")
            friendly = char_image(cid, "portrait_friendly")
            for p in v.get("places") or []:
                entry = dict(
                    id=cid,
                    name=c.get("name") or cid,
                    act=p.get("act") or cid,
                    x=p.get("x", 0.5),
                    img=portrait,
                )
                if p.get("friendly") and friendly:
                    entry["img_friendly"] = friendly
                out.setdefault(p.get("loc") or "square", []).append(entry)
        return out

    NPCS = build_npcs()
    NPC_PLACEMENT = build_npc_placement()

    def npc_name(npc_id):
        c = char_get(npc_id)
        if c:
            return c.get("name") or npc_id
        return NPCS.get(npc_id, dict(name=npc_id))["name"]

    # 村庄里多个人并排站：按 1080×1440 立绘缩到 806 高（约 604 宽），三个人也放得下
    VILLAGE_NPC_ZOOM = 0.56

    # 一个地点的站位：≤2 人照各自数据里的 x 摆；≥3 人自动均分并把立绘缩一档，
    # 免得后来的同伴和原有人物压在一起（数据里的 x 仍表示「想站哪一侧」）。
    VILLAGE_LANE_STEP = 0.26

    def village_layout(loc_id):
        """[(npc_entry, 屏幕 x 比例, 立绘缩放), ...]，按 x 从左到右"""
        lst = sorted(NPC_PLACEMENT.get(loc_id, []), key=lambda n: n["x"])
        n = len(lst)
        if n <= 2:
            return [(e, e["x"], VILLAGE_NPC_ZOOM) for e in lst]
        zoom = 0.46 if n == 3 else 0.40
        step = VILLAGE_LANE_STEP if n <= 4 else 1.0 / (n + 1)
        start = 0.5 - step * (n - 1) / 2.0
        return [(e, round(start + i * step, 4), zoom) for i, e in enumerate(lst)]


# 对话时的站姿：高度 1008px（素材清单里的 1000px 基准），底部贴屏
transform npc_stand:
    xalign 0.5
    yalign 1.0
    yoffset -18
    zoom 0.70


# 头顶任务标记的浮动：慢慢上浮再落回，像悬在那儿
transform npc_marker_bob:
    subpixel True
    block:
        ease 0.9 yoffset -8
        ease 0.9 yoffset 0
        repeat
