# characters/_registry.rpy —— 角色注册中心（所有角色共用的唯一入口）
#
# 目录约定（新增角色只要照着做，公共文件一行都不用改）：
#
#   game/characters/<角色 id>/
#       character.rpy      角色数据：名字、称号、立绘、普通战斗面板、特殊战斗技能与台词
#       dialogue.rpy       角色专属剧本（相遇、村庄对话、特殊战斗开场/胜负）
#       images/            角色立绘（1080×1440 透明 PNG）
#       videos/            特殊战斗循环动画（webm）
#
# 角色数据里所有素材路径都写**相对角色目录**的文件名，
# 由 char_video_path() / char_image() 补成完整路径，搬目录时不用改配置。
#
# 命名提醒：Ren'Py 加载顺序是按路径排序的，characters/ 排在 scripts/ 之前，
# 所以本文件用 init -100 建注册表，角色文件用 init -90 注册，
# 公共脚本（init 0）读取时一定已经注册完毕。

init -100 python:

    CHARACTERS = {}          # id -> 角色配置 dict
    CHAR_ORDER = []          # 注册顺序，用于稳定地生成列表

    def register_character(data):
        """注册一个角色。同 id 重复注册会覆盖，方便反复调配置"""
        cid = data["id"]
        data.setdefault("name", cid)
        data.setdefault("short", data["name"])
        data.setdefault("title", "")
        data.setdefault("role", "npc")            # companion = 可收服的同伴 / npc = 村民
        data.setdefault("color", "#e8c48a")
        data.setdefault("speaker", cid)           # character.rpy 里 define 的变量名
        data.setdefault("map_location", "")
        data.setdefault("default_unlocked", False)
        data.setdefault("assets", {})
        data.setdefault("normal_battle", {})
        data.setdefault("h_battle", {})
        data.setdefault("village", {})
        data.setdefault("quests", [])
        data.setdefault("roster", {})          # 冒险者名录面板（只填了的角色才会出现）

        CHARACTERS[cid] = data
        if cid not in CHAR_ORDER:
            CHAR_ORDER.append(cid)
        return data

    # ---------------- 基础查询 ----------------

    def char_get(cid):
        return CHARACTERS.get(cid or "")

    def char_exists(cid):
        return bool(cid) and cid in CHARACTERS

    def char_name(cid, short=False):
        c = char_get(cid)
        if not c:
            return cid or ""
        return (c.get("short") if short else c.get("name")) or cid

    def char_speaker(cid):
        """取这个角色的 Character 对象（由 character.rpy 里的 define 提供）"""
        c = char_get(cid) or {}
        return getattr(renpy.store, c.get("speaker") or cid, None)

    def _char_file(cid, fn):
        """角色数据里写相对文件名就补成 characters/<id>/images/<文件名>"""
        if not fn:
            return ""
        if "/" in fn or "\\" in fn:
            return fn
        return "characters/%s/images/%s" % (cid, fn)

    def char_image(cid, key, default=""):
        """角色素材：写相对文件名就补成 characters/<id>/images/<文件名>"""
        assets = (char_get(cid) or {}).get("assets") or {}
        return _char_file(cid, assets.get(key) or default)

    def chars_with_role(role):
        return [CHARACTERS[cid] for cid in CHAR_ORDER if CHARACTERS[cid].get("role") == role]

    # ---------------- 冒险者名录 ----------------

    def char_roster(cid):
        return (char_get(cid) or {}).get("roster") or {}

    def roster_all_ids():
        """填了 roster 配置的全部角色（**含还没入队的**）。
        只给自检 / 内部遍历用，界面一律走 roster_ids()。"""
        out = [cid for cid in CHAR_ORDER if char_roster(cid)]
        out.sort(key=lambda c: (char_roster(c).get("order", 99), c))
        return out

    def roster_ids():
        """冒险者名录里真正出现的名单：**只收已入队的同伴**。

        未入队的人连卡片都不占位 —— 名册是「我的队伍」，不是「全镇人物图鉴」；
        要知道她在哪、怎么入队，去村庄里找她本人谈。"""
        return [cid for cid in roster_all_ids() if roster_recruited(cid)]

    # ---------------- 立绘标准：一套标准，所有角色共用 ----------------
    #
    # 这里只有**一个标准**，没有「某人专用的缩放 / 站位」：
    #   立绘 portrait 1080×1440 透明底，头顶 y=127、脚底 y=1394
    #   出战 back     960×1400 透明底，同一比例（头顶 8.82%、脚底 96.81%）
    #   头像 avatar   256×256，由标准化后的立绘按固定窗口裁出
    # 素材不符就改素材（tools/asset_frame.py --fix），代码里不会为哪个角色单独挪位置。
    CHAR_ART = dict(portrait=(1080, 1440), back=(960, 1400), avatar=(256, 256),
                    top=127, bottom=1394,
                    band_top=0.0882, band_bottom=0.9681)

    def char_art_ok(path, kind="portrait"):
        """这张素材的画布是否符合标准（尺寸对、能加载）"""
        if not path or not renpy.loadable(path):
            return False
        try:
            size = renpy.image_size(path)
        except Exception:
            size = None
        return tuple(size or ()) == CHAR_ART.get(kind, CHAR_ART["portrait"])

    def roster_avatar(cid):
        return char_image(cid, "avatar")


    def roster_has_portrait(cid):
        """有没有真正的立绘素材（头像是方形图标，不算）"""
        if char_image(cid, "portrait"):
            return True
        return renpy.loadable("characters/%s/images/char_%s_normal.png" % (cid, cid))

    def roster_portrait(cid):
        """名录立绘：优先角色配置里的 portrait，其次角色目录下的 char_<id>_normal.png，
        都没有就用头像顶上"""
        p = char_image(cid, "portrait")
        if p:
            return p
        guess = "characters/%s/images/char_%s_normal.png" % (cid, cid)
        if renpy.loadable(guess):
            return guess
        return roster_avatar(cid)

    # 原图尺寸缓存：只在第一次用到时解码一次，避免每帧都读盘
    _ROSTER_SRC_SIZE = {}

    def _roster_src_size(path):
        """原图尺寸：renpy.image_size 拿不到（比如测试里图像缓存还没建好）就直接解码一次。
        失败不写缓存，下次再试，免得一次异常把整轮的立绘都变成拉伸版。"""
        if path not in _ROSTER_SRC_SIZE:
            size = None
            try:
                size = renpy.image_size(path)
            except Exception:
                try:
                    size = im.Image(path).load().get_size()
                except Exception:
                    size = None
            if size is None:
                return None
            _ROSTER_SRC_SIZE[path] = size
        return _ROSTER_SRC_SIZE[path]

    def _roster_crop_box(size, w, h, keep=1.0):
        """算 cover 裁切框：宽度居中、顶部对齐，比例与目标 w×h 一致"""
        sw, sh = float(size[0]), float(size[1])
        ratio = float(w) / float(h)
        ch = min(sh, sw / ratio) * keep   # 竖版裁切窗口：能取多高就取多高
        cw = ch * ratio
        x0 = (sw - cw) / 2.0
        # 裁切框必须是整数像素
        return (int(round(x0)), 0, int(round(cw)), int(round(ch)))

    def _roster_cover(src, size, w, h, keep=1.0):
        """按 cover 方式裁成 w×h：宽度居中、顶部对齐，头肩一定留在画面里。
        keep<1 时只取原图上方的一段（小尺寸版面用，避免全身缩成小人）。

        先用 im.Crop 真正裁出 w:h 比例的窗口，再等比缩放到目标尺寸。
        不能写成 Transform(crop=..., zoom=...)：那样缩放和裁切会打架，
        立绘会被横向压窄两成左右（看起来像被挤扁了）。"""
        box = _roster_crop_box(size, w, h, keep)
        return Transform(im.Crop(src, box), xysize=(int(w), int(h)))

    def roster_portrait_panel(cid, w, h, keep=1.0):
        """名录的立绘式大图：
        有立绘 -> 立绘裁满整块（就是立绘本来的用法）；
        只有方形头像 -> 整张头像放大居中，背后垫一层同图的柔光放大版本填满竖版空间，
        这样版面是满的，脸也不会被裁掉"""
        w, h = int(w), int(h)
        src = roster_portrait(cid)
        if not src:
            return Null(width=w, height=h)
        size = _roster_src_size(src)
        if not size:
            return Transform(src, xysize=(w, h))
        if roster_has_portrait(cid):
            return _roster_cover(src, size, w, h, keep)
        back = Transform(_roster_cover(src, size, w, h), blur=30, alpha=0.85)
        fw = int(w * 1.22)                       # 头像略放大，比原尺寸更占版面
        front = Transform(src, xysize=(fw, fw))
        return Composite((w, h), (0, 0), back, ((w - fw) // 2, (h - fw) // 2), front)

    # ---------------- 技能：角色只写 id，数据在 data/skills.json ----------------
    #
    # 角色表里出现的一切技能字段都只是 **id 字符串**：
    #   normal_battle.skills  ["sk_herb_throw", ...]
    #   normal_battle.special "sp_nature_revival"
    #   normal_battle.assist_skill "as_starlight_heal"
    #   h_battle.binds        [{"skill": "hb_xxx", "videos": [...], "cast_lines": [...]}]
    # 技能的名字 / 消耗 / 数值 / 描述全部由 00_skills.rpy 解析出来。
    # 角色独有的只剩「用哪支动画、说哪句台词」——那是素材与配音，不是技能数据。
    #
    # 解析结果按 cid 缓存：战斗脚本会往技能对象里写 kind / sizes 之类的运行期字段，
    # 必须保证同一个角色每次拿到的是同一批对象。

    _CHAR_SKILL_CACHE = {}

    def _char_skill_ids(v):
        if not v:
            return []
        if isinstance(v, str):
            return [v]
        return [x for x in v if isinstance(x, str)]

    def _char_hb_bind(cid, bind):
        """把「JSON 里的招式」和「这个角色的素材 / 台词」合成一份运行时技能"""
        base = hb_skill_def(bind.get("skill"))
        if not base:
            return None
        sk = dict(base)
        sk["videos"] = list(bind.get("videos") or [])
        sk["cast_lines"] = list(bind.get("cast_lines") or [])
        sk["leech_lines"] = list(bind.get("leech_lines") or [])
        # 这两项是「这名角色怎么用这招」，不是招式本身，所以允许角色覆盖
        for key in ("opening", "finisher"):
            if key in bind:
                sk[key] = bool(bind[key])
        return sk

    def _char_skill_pack(cid):
        if cid in _CHAR_SKILL_CACHE:
            return _CHAR_SKILL_CACHE[cid]
        nb = (char_get(cid) or {}).get("normal_battle") or {}
        hb = (char_get(cid) or {}).get("h_battle") or {}
        pack = dict(
            nb=[dict(sk) for sk in (nb_skill(i) for i in _char_skill_ids(nb.get("skills"))) if sk],
            special=dict(nb_special(nb.get("special")) or {}) or None,
            assist=dict(nb_assist(nb.get("assist_skill")) or {}) or None,
            hb=[sk for sk in (_char_hb_bind(cid, b) for b in (hb.get("binds") or [])
                              if hasattr(b, "get")) if sk],
        )
        _CHAR_SKILL_CACHE[cid] = pack
        return pack

    # ---------------- 特殊战斗：技能 ----------------

    def char_h(cid):
        return (char_get(cid) or {}).get("h_battle") or {}

    def char_h_skills(cid):
        """特殊战斗招式：skills.json 的招式 + 本人绑的动画与台词"""
        return _char_skill_pack(cid)["hb"]

    def char_h_skill(cid, sid):
        for sk in char_h_skills(cid):
            if sk["id"] == sid:
                return sk
        return None

    def char_skill_kind(sk):
        """双向交融 / 单向挑逗：由 is_mutual 推出，两者共用同一套数值流程"""
        return "dual" if sk.get("is_mutual") else "solo"

    def char_skill_videos(cid, sk):
        """一个技能可以挂多支动画；写相对文件名即可"""
        vids = sk.get("videos") or ([sk["file"]] if sk.get("file") else [])
        return [v for v in (char_video_path(cid, v) for v in vids) if v]

    def char_video_path(cid, fn):
        if not fn:
            return ""
        if "/" in fn or "\\" in fn:
            return fn
        return "characters/%s/videos/%s" % (cid, fn)

    def char_pick_video(cid, sk, last=""):
        """随机挑一支动画，尽量不跟上一支重样（只有一支时就只能重复）"""
        vids = char_skill_videos(cid, sk)
        if not vids:
            return ""
        pool = [v for v in vids if v != last] or vids
        return renpy.random.choice(pool)

    # ---------------- 特殊战斗：台词 ----------------

    def char_h_lines(cid, key):
        return (char_h(cid).get("dialogues") or {}).get(key) or []

    def char_h_line(cid, key, default="", wrap=True):
        """从角色的台词组里随机取一句。配置里统一不带「」，这里补上"""
        pool = char_h_lines(cid, key)
        s = renpy.random.choice(pool) if pool else (default or "")
        if s and wrap and not s.startswith("「"):
            s = "「%s」" % s
        return s

    def char_action_lines(cid, action_id, high=False):
        """玩家指令的反应台词：calm/tease/rush/salve + 她满足度是否过半"""
        key = "on_player_%s_%s" % (action_id, "high" if high else "low")
        return char_h_line(cid, key)

    # ---------------- 普通战斗：助战 ----------------

    # ---------------- 普通战斗：出战立绘 / 面板 / 技能 ----------------
    #
    # 普通战斗用到的一切都从角色表的 normal_battle 取，战斗脚本里不再按角色名写死：
    #   back_sprite  出战立绘（写相对 images/ 的文件名，或从 game 根起的完整路径）
    #   max_hp/max_mp/atk/def_   1 级基准值（等级成长曲线在 03_normal_battle.rpy 统一给）
    #   assist_skill 助战技（状态页 / 村庄对话引用）
    #   skills       MP 技：{id, name, cost, kind=attack/heal/shield, power|heal, desc}
    #   special      S技（CP 奥义）：{id, name, cp, power, desc}

    def char_nb(cid):
        return (char_get(cid) or {}).get("normal_battle") or {}

    def char_nb_sprite(cid):
        """出战立绘：normal_battle.back_sprite → assets.back_sprite → 角色立绘兜底"""
        p = _char_file(cid, char_nb(cid).get("back_sprite"))
        if p:
            return p
        return char_image(cid, "back_sprite") or char_image(cid, "portrait")

    def char_nb_skills(cid):
        """普通战斗 MP 技：角色表只登记 id，招式本体来自 skills.json"""
        return _char_skill_pack(cid)["nb"]

    def char_nb_special(cid):
        """S技；没配（或 id 没登记）返回 None，由战斗层给通用兜底"""
        return _char_skill_pack(cid)["special"]

    def char_combat_skill_rows(cid):
        """名录「战斗技能与S技」页：由解析后的技能表生成，
        所以改技能只改 skills.json 一处，战斗表现与名录说明永远一致"""
        rows = []
        for sk in char_nb_skills(cid):
            rows.append(dict(
                name=sk["name"],
                type=sk.get("type") or skill_kind_label(sk),
                cost="MP %d" % int(sk.get("cost", 0)),
                desc=sk.get("desc", ""),
            ))
        sp = char_nb_special(cid)
        if sp:
            rows.append(dict(
                name=sp["name"],
                type=sp.get("type") or "奥义",
                cost="CP %d (S技)" % int(sp.get("cp", 100)),
                desc=sp.get("desc", ""),
            ))
        return rows

    def char_assist(cid):
        """助战技（名字 + 威力）：同样只认 skills.json 的 id"""
        sk = _char_skill_pack(cid)["assist"] or {}
        return (sk.get("name") or "援护", sk.get("power") or 15)


# ---------------- 立绘自动注册 ----------------
#
# 角色目录里的立绘按下面的约定命名，就**不用再改 scripts/01_assets.rpy**：
#   assets.portrait          -> image char_<id>
#   assets.portrait_friendly -> image char_<id>_smile
#   assets.portrait_angry    -> image char_<id>_angry
#
# assets.image 可以改基础名（老角色沿用 char_blacksmith / char_shop_owner 这种名字）。
# 01_assets.rpy 里用 image 语句手写过的名字会先注册，这里检测到同名就跳过 —— 手写定义永远优先。
# 素材文件缺了也不报错：art_sprite 会给一张带标注的占位卡，方便先跑通再补图。

init 10 python:

    def char_image_names(cid):
        """这个角色按约定会注册的 (image 名, 素材 key) 列表"""
        a = (char_get(cid) or {}).get("assets") or {}
        base = a.get("image") or ("char_" + cid)
        return [(base, "portrait"),
                (base + "_smile", "portrait_friendly"),
                (base + "_angry", "portrait_angry")]

    def char_auto_images():
        """给所有角色补上还缺的立绘 image 名，返回这次新注册的名字"""
        made = []
        for cid in CHAR_ORDER:
            color = (char_get(cid) or {}).get("color") or "#7b56c9"
            title = "立绘：%s" % char_name(cid)
            for name, key in char_image_names(cid):
                path = char_image(cid, key)
                if not path or renpy.has_image(name):
                    continue
                renpy.image(name, art_sprite(path, color, title, "1080×1440 透明"))
                made.append(name)
        return made

    char_auto_images()
