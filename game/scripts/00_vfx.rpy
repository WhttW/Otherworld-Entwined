# 00_vfx.rpy —— 技能特效（data/vfx.json 是唯一数据源）
#
# 分工和技能 / 装备一致：
#   · data/vfx.json 放**特效本身**：用哪张图、显示多大、多久、关键帧怎么动；
#   · data/skills.json 的技能只写 vfx / cutin 的 id；
#   · 角色文件不写特效 —— 换个角色用同一招，特效跟着技能走。
#
# 关键帧（keys）逐帧插值：t 是 0~1 的进度，可写 zoom / alpha / rot / x / y。
# 动画由 Transform 的 function 驱动，按**真实时间**算进度，所以界面重绘不会让动画重播。
# 新增特效只要：把图丢进 game/images/vfx/，在 JSON 里加一条，再让技能引用它。

init -94 python:

    import json as _vfx_json
    import time as _vfx_time

    def _vfx_load():
        with renpy.file("data/vfx.json") as fh:
            return _vfx_json.loads(fh.read().decode("utf-8"))

    _VFX_DATA = _vfx_load()

    def _vfx_index(rows):
        out = {}
        for row in rows or []:
            if not hasattr(row, "get") or not row.get("id"):
                continue
            out[row["id"]] = dict(row)
        return out

    VFX_BY_ID = _vfx_index(_VFX_DATA.get("vfx"))
    VFX_DEFAULT = _VFX_DATA.get("defaults") or {}

    # 关键帧允许出现的字段与缺省值
    VFX_KEY_FIELDS = dict(zoom=1.0, alpha=1.0, rot=0.0, x=0.0, y=0.0)

    def vfx_spec(vid):
        """某支特效的定义；不在 JSON 里就是 None"""
        return VFX_BY_ID.get(vid) if isinstance(vid, str) else None

    def vfx_path(vid):
        spec = vfx_spec(vid)
        return ("images/vfx/" + spec["file"]) if spec and spec.get("file") else ""

    def vfx_dur(vid, default=0.0):
        """播放时长（秒），战斗界面按它计时清除"""
        spec = vfx_spec(vid)
        if not spec:
            return default
        try:
            return float(spec.get("dur") or VFX_DEFAULT.get("dur") or 0.6)
        except (TypeError, ValueError):
            return default

    def vfx_base_size(vid):
        """按 size 与图片原始比例算出显示尺寸（size 是长边上限）"""
        spec = vfx_spec(vid)
        if not spec:
            return (0, 0)
        try:
            base = float(spec.get("size") or VFX_DEFAULT.get("size") or 700)
        except (TypeError, ValueError):
            base = 700.0
        aspect = spec.get("aspect")
        if aspect:
            try:
                aspect = float(aspect)
            except (TypeError, ValueError):
                aspect = 0.0
        if not aspect:
            try:
                iw, ih = renpy.image_size(vfx_path(vid))
                aspect = float(iw) / float(ih or 1)
            except Exception:
                aspect = 1.0
        if aspect >= 1.0:
            return (max(1, int(round(base))), max(1, int(round(base / aspect))))
        return (max(1, int(round(base * aspect))), max(1, int(round(base))))

    def _vfx_num(d, key, fallback=None):
        v = d.get(key)
        if v is None:
            v = VFX_KEY_FIELDS.get(key, 0.0) if fallback is None else fallback
        try:
            return float(v)
        except (TypeError, ValueError):
            return float(VFX_KEY_FIELDS.get(key, 0.0))

    def _vfx_apply(trans, spec, vals):
        # 位置由外层 Fixed 里的 xpos/ypos 决定，这里只改「动画属性」
        trans.zoom = vals["zoom"]
        trans.alpha = vals["alpha"]
        trans.rotate = vals["rot"]
        trans.xoffset = vals["x"]
        trans.yoffset = vals["y"]
        trans.blend = "normal"

    def _vfx_value_at(spec, t):
        """把 t（0~1）映射成一组插值后的属性"""
        keys = spec.get("keys") or []
        if not keys:
            return dict(VFX_KEY_FIELDS)
        if t <= _vfx_num(keys[0], "t"):
            return dict((k, _vfx_num(keys[0], k)) for k in VFX_KEY_FIELDS)
        if t >= _vfx_num(keys[-1], "t", 1.0):
            return dict((k, _vfx_num(keys[-1], k)) for k in VFX_KEY_FIELDS)

        prev, nxt = keys[0], keys[-1]
        for i in range(1, len(keys)):
            if _vfx_num(keys[i], "t") >= t:
                prev, nxt = keys[i - 1], keys[i]
                break
        a, b = _vfx_num(prev, "t"), _vfx_num(nxt, "t")
        u = 0.0 if b <= a else (t - a) / (b - a)
        u = u * u * (3.0 - 2.0 * u)          # smoothstep：起步收尾都有一点缓冲
        out = {}
        for key in VFX_KEY_FIELDS:
            out[key] = _vfx_num(prev, key) + (_vfx_num(nxt, key) - _vfx_num(prev, key)) * u
        return out

    def _vfx_anim(spec, t0):
        """Transform 的 function：按真实时间推进，界面重绘不会打断"""

        def fn(trans, st, at):
            dur = float(spec.get("dur") or VFX_DEFAULT.get("dur") or 0.6)
            t = (_vfx_time.time() - t0) / dur if dur > 0 else 1.0
            _vfx_apply(trans, spec, _vfx_value_at(spec, max(0.0, t)))
            return None if t >= 1.0 else 0

        return fn

    def vfx_pos(vid, pos=None):
        """特效落点（**整数像素**）：pos 可给比例（<=1.0）或像素，不给就用 JSON 的 pos。

        落点只由「站位表」算出来，界面不写死数字 —— 敌人挪位置，特效跟着挪。

        必须返回 int：Ren'Py 的位置属性里 float 一律按「屏幕比例」解释（0.63 = 63%），
        只有 int 才是像素。返回 1209.6 会被当成 1209.6 倍屏宽，特效直接被推出画面。"""
        spec = vfx_spec(vid)
        if not spec:
            return (config.screen_width // 2, config.screen_height // 2)
        p = pos or spec.get("pos") or VFX_DEFAULT.get("pos") or (0.63, 0.5)
        try:
            px, py = float(p[0]), float(p[1])
        except (TypeError, ValueError, IndexError):
            px, py = 0.63, 0.5
        w, h = vfx_base_size(vid)
        if px <= 1.0:
            px *= config.screen_width
        if py <= 1.0:
            py *= config.screen_height
        # 敌人站在画面边缘，落点偏一点就会被切掉一半；把中心夹回屏内
        px = min(max(px, w * 0.30), config.screen_width - w * 0.30)
        py = min(max(py, h * 0.30), config.screen_height - h * 0.25)
        return (int(round(px)), int(round(py)))

    def vfx_disp(vid, t0=None, pos=None):
        """返回一支可直接 add 的特效（动画 + 落点）。

        落点必须写在**这个 Transform 自己的** xpos/ypos 上，并且由它直接返回：
        再套一层没有位置属性的 Transform 会把尺寸算成 0，画面一片空。"""
        spec = vfx_spec(vid)
        path = vfx_path(vid)
        if not spec or not renpy.loadable(path):
            return Null()

        w, h = vfx_base_size(vid)
        iw, ih = (1024, 1024)
        try:
            iw, ih = renpy.image_size(path)
        except Exception:
            pass
        px, py = vfx_pos(vid, pos)
        return Transform(Transform(path, zoom=float(w) / float(iw or 1)),
                         xanchor=0.5, yanchor=0.5, xpos=px, ypos=py)


init 10 python:

    def vfx_audit():
        """特效来源自检：图在不在、关键帧合不合法、技能引用的 id 存不存在。

        返回问题列表，空列表 = 技能特效没有「引用了不存在的图 / 特效」。"""
        problems = []

        for vid, spec in sorted(VFX_BY_ID.items()):
            if not spec.get("file"):
                problems.append("特效 %s 没写 file" % vid)
            elif not renpy.loadable(vfx_path(vid)):
                problems.append("特效 %s 的图不存在：%s" % (vid, vfx_path(vid)))
            keys = spec.get("keys") or []
            if len(keys) < 2:
                problems.append("特效 %s 的关键帧少于 2 帧" % vid)
                continue
            last = -1.0
            for key in keys:
                t = _vfx_num(key, "t", -1.0)
                if t < 0 or t > 1:
                    problems.append("特效 %s 的关键帧 t 超出 0~1：%s" % (vid, t))
                if t < last:
                    problems.append("特效 %s 的关键帧 t 没有递增：%s" % (vid, t))
                last = t
            if _vfx_num(keys[-1], "t", -1.0) != 1.0:
                problems.append("特效 %s 的最后一帧 t 必须写 1.0" % vid)

        for sid, sk in sorted(NB_SKILLS.items()):
            v = sk.get("vfx")
            if v and not vfx_spec(v):
                problems.append("技能 %s 引用了不存在的特效 %s" % (sid, v))
        for sid, sk in sorted(NB_SPECIALS.items()):
            for field in ("vfx", "cutin"):
                v = sk.get(field)
                if v and not vfx_spec(v):
                    problems.append("S技 %s 的 %s 引用了不存在的特效 %s" % (sid, field, v))
        return problems

    store.vfx_audit_problems = vfx_audit()
    if store.vfx_audit_problems:
        print("[vfx] 技能特效自检发现问题：")
        for _p in store.vfx_audit_problems:
            print("  - " + _p)
