# -*- coding: utf-8 -*-
"""把外部角色文件夹转成本项目可直接运行的角色包，并输出「缺什么」体检报告。

用法：
    python tools/import_character.py "D:/DownLoad/雪之下雪乃"              # 只体检 + 生成草案
    python tools/import_character.py "D:/DownLoad/雪之下雪乃" --install     # 装进 game/characters/<id>/
    python tools/import_character.py "..." --out _import/yukino            # 指定草案目录
    python tools/import_character.py "..." --tempo 0.4                     # 把数值节奏压到 40%

约定：参考文件夹 = 角色配置.json + image/（立绘）+ video/（特殊战斗动画）。
字段对照与「为什么这么映射」见 docs/CHARACTER_SPEC.md。
"""

from __future__ import print_function

import io
import json
import os
import re
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = os.path.join(ROOT, "game")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asset_frame                      # noqa: E402  立绘标准与归一化

# 参考配置里立绘的 key（也兼容中文文件名）
SPRITE_KEYS = {
    "portrait": ("normal", "default", "常态", "正常"),
    "portrait_friendly": ("smile", "微笑"),
    "portrait_angry": ("angry", "生气"),
    "battle_back": ("battle_back", "battle", "战斗"),
}
SPRITE_HINTS = {
    "portrait": ("常态", "正常"),
    "portrait_friendly": ("微笑",),
    "portrait_angry": ("生气",),
    "battle_back": ("战斗",),
}


# ---------------------------------------------------------------- 读取

def read_json(path):
    with io.open(path, encoding="utf-8") as f:
        return json.load(f)


def find_config(folder):
    """优先 角色配置.json，其次目录里唯一的 *.json"""
    prefer = os.path.join(folder, "角色配置.json")
    if os.path.isfile(prefer):
        return prefer
    cands = [os.path.join(folder, f) for f in sorted(os.listdir(folder))
             if f.lower().endswith(".json")]
    if len(cands) == 1:
        return cands[0]
    raise SystemExit("找不到角色配置 JSON：%s" % folder)


def hb_tick_time():
    """从 04_h_battle.rpy 读挂机增长间隔，避免两边写死不一致"""
    p = os.path.join(GAME, "scripts", "04_h_battle.rpy")
    try:
        with io.open(p, encoding="utf-8") as f:
            m = re.search(r"HB_TICK_TIME\s*=\s*([0-9.]+)", f.read())
        if m:
            return float(m.group(1))
    except IOError:
        pass
    return 1.1


def load_equipment():
    p = os.path.join(GAME, "data", "equipment.json")
    if not os.path.isfile(p):
        return []
    return read_json(p).get("items") or []


SKILLS_PATH = os.path.join(GAME, "data", "skills.json")


def load_skills():
    """技能主数据。角色表只能引用这里的 id，所以导入新角色时把新技能**登记进这里**。"""
    if not os.path.isfile(SKILLS_PATH):
        return {"version": 1, "nb_skills": [], "nb_specials": [],
                "nb_assists": [], "hb_skills": []}
    return read_json(SKILLS_PATH)


def save_skills(data):
    with io.open(SKILLS_PATH, "w", encoding="utf-8") as f:
        f.write(json.dumps(data, ensure_ascii=False, indent=1))


def skill_id(prefix, cid, raw, fallback):
    """生成稳定、ASCII 的技能 id：sk_<角色>_<参考 id 或序号>"""
    slug = "".join(ch if (ch.isalnum() and ch.isascii()) or ch == "_" else "_"
                   for ch in str(raw or "")).strip("_").lower()
    return "%s_%s_%s" % (prefix, cid, slug or fallback)


def upsert(rows, row):
    """按 id 覆盖写进技能池（重复导入同一个角色不会留下两份）"""
    for i, old in enumerate(rows):
        if old.get("id") == row["id"]:
            rows[i] = row
            return row
    rows.append(row)
    return row


def next_roster_order():
    """现有角色的最大 roster.order + 1"""
    top = 0
    base = os.path.join(GAME, "characters")
    for cid in os.listdir(base):
        p = os.path.join(base, cid, "character.rpy")
        if not os.path.isfile(p):
            continue
        with io.open(p, encoding="utf-8") as f:
            for m in re.finditer(r"order=(\d+)", f.read()):
                top = max(top, int(m.group(1)))
    return top + 1


def default_equip(items):
    """按槽位挑一件最低品级的装备当初始配装（不许凭空造 id）"""
    rank = {"N": 0, "R": 1, "SR": 2, "SSR": 3}
    out = {}
    for slot in ("weapon", "armor", "accessory", "relic"):
        pool = [it for it in items if it.get("slot") == slot]
        if not pool:
            continue
        pool.sort(key=lambda it: (rank.get(it.get("tier"), 9), it["id"]))
        out[slot] = pool[0]["id"]
    return out


# ---------------------------------------------------------------- 素材

def resolve_sprite(src, key):
    """按 key / 文件名提示在 image/ 里找对应的立绘"""
    sprites = ((src.get("assets") or {}).get("sprites") or {})
    for k in SPRITE_KEYS[key]:
        if k in sprites:
            return sprites[k]
    names = list(sprites.values())
    for hint in SPRITE_HINTS[key]:
        for n in names:
            if hint in os.path.basename(n):
                return n
    # 兜底：按中文文件名猜
    img_dir = os.path.join(os.path.dirname(CONFIG_PATH), "image")
    if os.path.isdir(img_dir):
        for f in sorted(os.listdir(img_dir)):
            for hint in SPRITE_HINTS[key]:
                if hint in f:
                    return f
    return ""


CONFIG_PATH = ""


def image_dims(path):
    try:
        from PIL import Image
        with Image.open(path) as im:
            return im.size
    except Exception:
        return None


def prep_image(src_path, dst_path, box):
    """立绘按**统一标准**落位：等比缩放到「头顶—脚底」正好等于标准跨度，
    水平居中、脚底贴标准线（与 tools/asset_frame.py 同一套规则）。
    box 只用来判断是立绘（1080×1440）还是出战图（960×1400）。"""
    subject = "portrait" if box[0] >= 1000 else "back"
    try:
        return asset_frame.normalize_path(src_path, dst_path, subject)
    except Exception:
        shutil.copyfile(src_path, dst_path)
        return False


def prep_avatar(src_path, dst_path, side=256):
    """头像：固定窗口从（已标准化的）立绘裁，所有人同一块位置"""
    try:
        return asset_frame.make_avatar(src_path, dst_path)
    except Exception:
        return False


# ---------------------------------------------------------------- 转换

def as_list(v):
    if not v:
        return []
    return v if isinstance(v, list) else [v]


def convert(src, folder, tempo=1.0):
    """参考配置 -> 本项目角色表；同时收集体检报告四栏"""
    cid = str(src.get("id") or "").strip().lower()
    if not re.match(r"^[a-z][a-z0-9_]*$", cid or ""):
        raise SystemExit("id 不合法（只能小写字母/数字/下划线，且字母开头）：%r" % cid)

    name = src.get("name") or cid
    stats = src.get("stats") or {}
    hsrc = src.get("h_battle") or {}
    trig = hsrc.get("trigger_lines") or {}
    tick = hb_tick_time()
    items = load_equipment()

    rep = {"mapped": [], "auto": [], "need": [], "unsupported": [], "media": []}

    # ---- 立绘 ----
    files = dict((k, resolve_sprite(src, k)) for k in SPRITE_KEYS)
    assets = {}
    asset_plan = []                    # (源文件名, 目标文件名, 目标尺寸)
    if files["portrait"]:
        assets["portrait"] = "char_%s_normal.png" % cid
        asset_plan.append((files["portrait"], assets["portrait"], (1080, 1440)))
    if files["portrait_friendly"]:
        assets["portrait_friendly"] = "char_%s_smile.png" % cid
        asset_plan.append((files["portrait_friendly"], assets["portrait_friendly"], (1080, 1440)))
    if files["portrait_angry"]:
        assets["portrait_angry"] = "char_%s_angry.png" % cid
        asset_plan.append((files["portrait_angry"], assets["portrait_angry"], (1080, 1440)))
    assets["sprite"] = assets.get("portrait_friendly") or assets.get("portrait") or ""
    assets["avatar"] = "avatar.png"
    rep["auto"].append("名录头像 avatar.png：从立绘上部裁一张 256×256 方图")

    if not files["portrait"]:
        rep["need"].append("立绘：没有可识别的「常态 / normal」立绘，先补一张 1080×1440 透明 PNG")
    if not files["portrait_friendly"]:
        rep["need"].append("微笑立绘：缺「微笑 / smile」，村庄里的亲近表情会退回普通立绘")
    if not files["portrait_angry"]:
        rep["auto"].append("生气立绘：缺，脚本里不会用到，可后补")

    # ---- 普通战斗 ----
    back = "char_%s_back.png" % cid
    if files["battle_back"]:
        asset_plan.append((files["battle_back"], back, (960, 1400)))
    else:
        rep["need"].append("出战立绘：缺「战斗 / battle_back」，普通战斗里会顶一张占位卡")

    nb = dict(back_sprite=back,
              max_hp=int(stats.get("max_hp") or 120),
              max_mp=int(stats.get("max_mp") or 60),
              atk=int(stats.get("atk") or 20),
              # 运行时读的是 def_（def 是保留字），JSON 里写 def 由脚本转过来
              **{"def_": int(stats.get("def") or 8)})
    if stats:
        rep["mapped"].append("stats.max_hp / max_mp / atk / def → normal_battle 的 1 级基准面板")
        rep["need"].append(
            "stats 是 Lv%d 面板，本项目按「1 级基准 + 等级成长」算：现在直接当基准用，"
            "她的实际 HP 会比参考高一截，觉得偏强就把 max_hp 等按比例调小" % int(stats.get("level") or 1))

    # ---- 技能：写进 data/skills.json，角色表只留 id ----
    skdb = load_skills()
    skill_ids = []
    kind_map = {"damage": "attack", "damage_debuff": "attack", "debuff": "attack",
                "heal": "heal", "heal_self": "heal", "shield": "shield"}
    for i, sk in enumerate(as_list(src.get("combat_skills"))):
        t = str(sk.get("type") or "damage")
        kind = kind_map.get(t) or ("heal" if t.startswith("heal") else "attack")
        sid = skill_id("sk", cid, sk.get("id"), str(i + 1))
        row = dict(id=sid,
                   name=sk.get("name") or "技能",
                   cost=int(sk.get("mp_cost") or 10),
                   kind=kind,
                   desc=sk.get("desc") or "")
        if kind == "attack":
            row["power"] = float(sk.get("power") or 1.2)
        else:
            row["heal"] = int(round(float(sk.get("power") or 1.0) * 20))
        upsert(skdb["nb_skills"], row)
        skill_ids.append(sid)
    if skill_ids:
        nb["skills"] = skill_ids
        rep["mapped"].append("combat_skills → skills.json 的 nb_skills（新登记 %s），"
                             "角色表只写 id" % "、".join(skill_ids))
        if any(sid for sid in skill_ids):
            rep["need"].append("参考里的 heal/shield 没有具体回复数值，现在按 power×20 折算，需要你校一下")
    else:
        rep["need"].append("普通战斗技能：combat_skills 是空的，普通战斗里她只会普攻")

    # 助战技
    asst_id = skill_id("as", cid, "", "assist")
    first_nb = skdb["nb_skills"][-1] if skill_ids else {}
    upsert(skdb["nb_assists"], dict(id=asst_id,
                                    name=first_nb.get("name") or "援护",
                                    power=15,
                                    desc="在同伴出手的间隙替队伍兜一手。"))
    nb["assist_skill"] = asst_id
    rep["auto"].append("助战技能：参考没有这一项，登记成 %s（沿用第一招的名字 + 威力 15）" % asst_id)

    # S技
    ssrc = src.get("special_skill") or src.get("s_skill") or {}
    if isinstance(ssrc, dict) and ssrc.get("name"):
        sp_id = skill_id("sp", cid, ssrc.get("id"), "special")
        upsert(skdb["nb_specials"], dict(id=sp_id,
                                        name=ssrc["name"],
                                        type=ssrc.get("type") or "奥义单体",
                                        cp=int(ssrc.get("cp") or 100),
                                        power=float(ssrc.get("power") or 2.5),
                                        desc=ssrc.get("desc") or ""))
        nb["special"] = sp_id
        rep["mapped"].append("special_skill / s_skill → skills.json 的 nb_specials（%s）" % sp_id)
    else:
        rep["need"].append("S技（CP 奥义）：参考没有，未配置；战斗会用通用兜底，想要就补 special_skill")

    # ---- 特殊战斗：招式本体进 skills.json，角色只留动画与台词 ----
    hb_binds = []
    video_plan = []          # [(源文件名, 目标文件名), ...]
    for i, sk in enumerate(as_list(hsrc.get("skills"))):
        mode = str(sk.get("mode") or "").lower()
        mutual = mode in ("mutual", "dual", "双向", "交融", "两者")
        per_e = float(sk.get("ejac_per_sec") or 0) * tempo
        per_s = float(sk.get("sat_per_sec") or 0) * tempo
        sid = skill_id("hb", cid, sk.get("id"), str(i + 1))
        row = dict(id=sid,
                   name=sk.get("name") or "招式",
                   is_mutual=mutual,
                   player_ejac_burst=int(round(per_e * 2)),
                   self_sat_burst=int(round(per_s * 2)) if mutual else 0,
                   tick_ejac=round(per_e * tick, 2),
                   tick_sat=round(per_s * tick, 2))
        if i == len(as_list(hsrc.get("skills"))) - 1 and mutual:
            row["finisher"] = True
        upsert(skdb["hb_skills"], row)

        # 视频统一改成 ASCII：<技能id>_<序号>.webm（源文件名可能是中文，打包时容易出问题）
        videos = []
        slug = sid
        for n, sv in enumerate(as_list(sk.get("videos"))):
            src_v = os.path.basename(sv)
            dst_v = "%s_%d%s" % (slug, n + 1, (os.path.splitext(src_v)[1] or ".webm").lower())
            videos.append(dst_v)
            video_plan.append((src_v, dst_v))
        cast = list(sk.get("cast_lines") or []) + list(sk.get("loop_lines") or [])
        hb_binds.append(dict(skill=sid, videos=videos, cast_lines=cast))

    if hb_binds:
        rep["auto"].append("player_ejac_burst：参考只有「每秒」，按 2 秒的量折算成一次性爆发")
        rep["auto"].append("self_sat_burst：单向技给 0，双向技按 2 秒的满足度折算")
        rep["auto"].append("tick_ejac / tick_sat：每秒值 × %.1f 秒（挂机增长间隔）" % tick)
        rep["auto"].append("招式本体登记进 skills.json 的 hb_skills，角色表只写 skill id + videos + cast_lines")
        rep["auto"].append("最后一招且为双向 → 标成 finisher（只在榨取阶段出现）")
        rep["unsupported"].append("weight（招式权重）：本项目等权随机，不读权重")
        rep["unsupported"].append("unlock_sat（解锁阈值）：本项目靠「第 3 波 / 射精过半」进入榨取阶段")
        rep["unsupported"].append("loop_lines（循环台词）：已并进 cast_lines，引擎没有单独的循环池")
        rep["unsupported"].append("base_ejac_pressure / skill_switch_interval / video_angle_interval："
                                  "本项目节奏由玩家出手驱动，不用这三个参数")
        # 艾琳现有的每秒增长约 0.9（tick_ejac 1.0 / 1.1 秒），拿它当手感基准
        max_rate = max([sk.get("tick_ejac", 0) / tick for sk in skdb["hb_skills"]
                        if sk.get("id", "").startswith("hb_%s_" % cid)] or [0.0])
        if max_rate > 1.3:
            rep["need"].append(
                "数值节奏：她最快的一招每秒推 %.1f，艾琳约 0.9，等于快 %.1f 倍；"
                "直接启用会打得很急，想贴近现有手感用 --tempo %.2f 再生成"
                % (max_rate, max_rate / 0.9, max(0.4, round(0.9 / max_rate, 2))))
    else:
        rep["need"].append("特殊战斗招式：h_battle.skills 是空的，没有奖励关可打")

    videos = video_plan
    if videos:
        rep["mapped"].append("h_battle.skills[].videos → characters/<id>/videos/（%d 支 webm，"
                             "已重命名为 ASCII）" % len(videos))
        miss = [src for src, _dst in videos
                if not os.path.isfile(os.path.join(folder, "video", src))]
        if miss:
            rep["need"].append("动画缺文件：%s" % "、".join(miss))

    def lines(key, fallback=None):
        v = trig.get(key)
        if v:
            return list(v)
        return list(fallback) if fallback else []

    dialogues = dict(
        battle_start=lines("battle_start"),
        on_player_calm_low=lines("on_player_calm") or lines("on_player_tease"),
        on_player_calm_high=lines("on_player_calm") or lines("on_player_tease"),
        on_player_tease_low=lines("on_player_tease"),
        on_player_tease_high=lines("on_player_tease"),
        on_player_rush_low=lines("on_player_speed_up") or lines("on_player_tease"),
        on_player_rush_high=lines("on_player_speed_up") or lines("on_player_tease"),
        player_ejac_50=lines("ejac_high") or lines("sat_high"),
        player_ejac_80=lines("ejac_high"),
        self_sat_50=lines("sat_high"),
        self_sat_80=lines("sat_high") or lines("ejac_high"),
        player_victory=lines("victory"),
        player_defeat=lines("defeat"),
    )
    if trig:
        rep["mapped"].append("trigger_lines.battle_start / victory / defeat → dialogues 同名两组")
        rep["auto"].append("on_player_calm / tease / speed_up：参考不分「她是否动情」，两套都用同一组")
        rep["auto"].append("ejac_high / sat_high：分别铺到 50% 与 80% 两个档位")

    missing_dlg = [k for k, v in dialogues.items() if not v]
    if missing_dlg:
        rep["need"].append("特殊战斗台词缺：%s（缺了就是气泡不说话，不影响判定）"
                           % "、".join(sorted(missing_dlg)))
    rep["need"].append("on_player_salve_*（草药反制反应）、rematch_start（再战开场）：参考没有，"
                       "现在留空 / 用开场台词兜底")

    hb = dict(max_satisfaction=int(hsrc.get("max_satisfaction") or 100),
              opening_skill=(hb_binds[0]["skill"] if hb_binds else ""),
              battle_bg="shop",
              binds=hb_binds,
              dialogues=dialogues)
    rep["auto"].append("战斗背景 battle_bg=shop：照艾琳的排布；立绘站位用全局 HB_CHAR_SEAT，不按角色调")
    rep["need"].append("battle_bg：她站在哪张背景（shop / gate / square / forest）需要你按剧情挑一张")

    # ---- 名录 ----
    eq = default_equip(items)
    roster = dict(order=next_roster_order(),
                  starting=False,
                  title=src.get("title") or "",
                  location="待定",
                  affection=0,
                  # 等级跟主角走、hp/mp/atk/def 取 normal_battle，这里只补三个展示属性
                  extra_stats=dict(spd=int(stats.get("spd") or 10),
                                   crit=int(stats.get("crit") or 5),
                                   endurance=int(stats.get("endurance") or 5)),
                  default_equip=eq,
                  bond_traits=[])
    rep["auto"].append("名录初始配装：从 equipment.json 里每个槽挑品级最低的一件（%s）"
                       % "、".join(eq.values()))
    rep["auto"].append("名录数值：等级跟主角同级，hp/mp/atk/def 直接用 normal_battle（不再另存一份）")
    rep["need"].append("初始配装：上面是自动挑的保底装备，按她的定位换成合适的（武器/护甲/饰品/圣物各一）")
    rep["need"].append("名录称号、驻地：title 已带过来，location 先写「待定」")
    rep["unsupported"].append("sensitivity（敏感度六部位）：本项目特殊战斗没有部位系统，未接入")
    rep["unsupported"].append("stats.tech：名录属性表只有 hp/mp/atk/def/spd/crit/endurance，技巧无对应字段")

    cfg = dict(id=cid, name=name, short=src.get("short") or name,
               title=src.get("title") or "", role="companion",
               color=src.get("color") or "#c9a4ff", speaker=cid,
               map_location="", default_unlocked=False,
               description=src.get("description") or "",
               assets=assets, normal_battle=nb, h_battle=hb,
               village=dict(label="village_%s" % cid,
                            places=[dict(loc="square", x=0.5, act=cid, friendly=True)]),
               roster=roster, quests=[])

    if not src.get("village"):
        rep["need"].append("村庄入场：参考没有「站在哪个地点 / 画面哪个位置」，"
                           "先按广场 x=0.5 摆，会和现有 NPC 重叠，需要你定 loc 与 x")
    rep["need"].append("入队方式：默认「村庄里和她说话就入队」（village_<id> 里调 roster_join），"
                       "要改条件就改那段剧本")
    rep["need"].append("角色介绍：description 已带过来，但界面暂时没有展示位；要放进名录的羁绊条目需你给文案")

    return cid, cfg, rep, asset_plan, videos, skdb


# ---------------------------------------------------------------- 输出

RPY_HEAD = '''# characters/{cid}/character.rpy —— {name}
#
# 由 tools/import_character.py 从外部角色配置生成，接手后按自己的口味改就行。
# 数据布局与 elin/character.rpy 完全一致：身份、立绘、普通战斗、特殊战斗、名录。
#
# 生成时做的假设（要改就改下面这些地方）：
{notes}

'''


def pyfmt(value, indent=4):
    """把配置摊成可读的 Python 字面量（双引号、真布尔）"""
    def dump(v, lv):
        pad = " " * (indent * lv)
        pad2 = " " * (indent * (lv + 1))
        if isinstance(v, dict):
            if not v:
                return "{}"
            rows = ["%s%s: %s," % (pad2, json.dumps(k, ensure_ascii=False), dump(val, lv + 1))
                    for k, val in v.items()]
            return "{\n" + "\n".join(rows) + "\n" + pad + "}"
        if isinstance(v, (list, tuple)):
            if not v:
                return "[]"
            rows = ["%s%s," % (pad2, dump(val, lv + 1)) for val in v]
            return "[\n" + "\n".join(rows) + "\n" + pad + "]"
        if isinstance(v, bool):
            return "True" if v else "False"
        if isinstance(v, (int, float)):
            return repr(v)
        return json.dumps(v, ensure_ascii=False)
    return dump(value, 0)


def render_rpy(cfg, rep):
    notes = []
    for s in rep["auto"]:
        notes.append("  # · %s" % s)
    for s in rep["need"]:
        if s:
            notes.append("  # · TODO %s" % s)
    notes = "\n".join(notes) or "  # · 无"

    # 配置摊成 Python 字面量：register_character({
    #                               "id": ...,
    #                           })
    expr = pyfmt(cfg, indent=4)
    compile("register_character(" + expr + ")", "<generated:%s>" % cfg["id"], "exec")

    lines = expr.split("\n")
    body = "    register_character(" + lines[0] + "\n"
    body += "\n".join("    " + ln for ln in lines[1:-1]) + "\n"
    body += "    " + lines[-1] + ")\n"

    return (RPY_HEAD.format(cid=cfg["id"], name=cfg["name"], notes=notes)
            + 'define %s = Character(%s, color=%s)\n\n\n'
              'init -90 python:\n\n' % (cfg["speaker"],
                                        json.dumps(cfg["name"], ensure_ascii=False),
                                        json.dumps(cfg["color"], ensure_ascii=False))
            + body)


DIALOGUE = '''# characters/{cid}/dialogue.rpy —— {name} 的专属剧本（生成草案）
#
# 三件事：村庄里怎么见面、怎么入队、奖励关的开场与结算。
# 台词是占位的，按她的性格重写一遍再用。

label village_{cid}:
    scene expression VILLAGE["square"]["bg"]
    # 村庄界面里的立绘会随屏幕一起收起，对话要自己把人摆回来
    if npc_db["{cid}"].is_recruited:
        show char_{cid}_smile at npc_stand
    else:
        show char_{cid} at npc_stand

    if not npc_db["{cid}"].is_recruited:
        {cid} "「……」（这里写相遇的第一句）"
        mc "「你是谁？」"
        {cid} "「{name}。别的先不说，你身上这股味道，刚从林子里出来吧。」"
        $ roster_join("{cid}", 10)
        "{name}加入了队伍。"
        return

    {cid} "「还想再来一次？」"

    menu:
        "「陪我练一场。」（奖励关）":
            call hb_start_battle("{cid}")
        "「下次吧。」":
            return


# ---------------- 特殊战斗：开场 ----------------

label hb_intro_{cid}:
    "（这里写开场前的动作与气氛）"
    return


# ---------------- 特殊战斗：她先撑不住 ----------------

label hb_win_{cid}:
    {cid} "「……这次算你赢了。」"
    return


# ---------------- 特殊战斗：你先撑不住 ----------------

label hb_lose_{cid}:
    {cid} "「就这点耐力，也敢来。」"
    return
'''


def write_media(asset_plan, videos, folder, dest):
    img_dir = os.path.join(dest, "images")
    vid_dir = os.path.join(dest, "videos")
    for d in (img_dir, vid_dir):
        if not os.path.isdir(d):
            os.makedirs(d)
    for src_name, dst_name, box in asset_plan:
        src_path = os.path.join(folder, "image", src_name)
        if not os.path.isfile(src_path):
            print("  !! 缺素材 %s" % src_path)
            continue
        prep_image(src_path, os.path.join(img_dir, dst_name), box)
    portrait = os.path.join(img_dir, os.path.basename(asset_plan[0][1])) if asset_plan else ""
    if portrait and os.path.isfile(portrait):
        prep_avatar(portrait, os.path.join(img_dir, "avatar.png"))
    for src_name, dst_name in videos:
        src_path = os.path.join(folder, "video", src_name)
        if os.path.isfile(src_path):
            shutil.copyfile(src_path, os.path.join(vid_dir, dst_name))


def report(cid, rep, cfg, where):
    print("\n================ 角色接入体检：%s (%s) ================" % (cfg["name"], cid))
    print("\n[可直接映射]")
    for s in rep["mapped"] or ["（无）"]:
        print("  + " + s)
    print("\n[自动补齐]")
    for s in rep["auto"] or ["（无）"]:
        print("  ~ " + s)
    print("\n[需要你确认 / 补]")
    for s in rep["need"] if s else []:
        if s:
            print("  ! " + s)
    print("\n[本项目不支持 / 已忽略]")
    for s in rep["unsupported"] or ["（无）"]:
        print("  x " + s)
    print("\n[生成物]  %s" % where)
    print("==================================================\n")


def main(argv):
    global CONFIG_PATH
    args = [a for a in argv[1:] if not a.startswith("--")]
    flags = [a for a in argv[1:] if a.startswith("--")]
    if not args:
        raise SystemExit(__doc__)
    folder = args[0].rstrip("\\/")
    install = "--install" in flags
    tempo = 1.0
    for f in flags:
        if f.startswith("--tempo="):
            tempo = float(f.split("=", 1)[1])
    if "--tempo" in flags:
        i = argv.index("--tempo")
        tempo = float(argv[i + 1])

    CONFIG_PATH = find_config(folder)
    src = read_json(CONFIG_PATH)
    cid, cfg, rep, asset_plan, videos, skdb = convert(src, folder, tempo)

    dest = os.path.join(GAME, "characters", cid) if install else \
        os.path.join(ROOT, "_import", cid)
    if install and os.path.isdir(dest):
        raise SystemExit("目标已存在，先手动清理：%s" % dest)
    if not os.path.isdir(dest):
        os.makedirs(dest)

    write_media(asset_plan, videos, folder, dest)
    # 技能数据写进 data/skills.json（角色表只引用 id）。草案阶段先落在草案目录里，
    # 免得给一个还没确认的角色提前往正式库里塞技能。
    if install:
        save_skills(skdb)
        print("技能已登记进 game/data/skills.json（角色表只写 id）")
    else:
        with io.open(os.path.join(dest, "skills.json"), "w", encoding="utf-8") as f:
            f.write(json.dumps(skdb, ensure_ascii=False, indent=1))
    with io.open(os.path.join(dest, "character.rpy"), "w", encoding="utf-8") as f:
        f.write(render_rpy(cfg, rep))
    dlg = os.path.join(dest, "dialogue.rpy")
    if install or not os.path.isfile(dlg):
        with io.open(dlg, "w", encoding="utf-8") as f:
            f.write(DIALOGUE.format(cid=cid, name=cfg["name"]))

    report(cid, rep, cfg, dest)
    if not install:
        print("草案在 %s，确认无误后加 --install 装上（会重写一份到 game/characters/%s/）。\n"
              % (dest, cid))
    else:
        print("已装到 game/characters/%s/。接着跑：\n"
              "  \"D:/Game/renpy-8.6.2-sdk/renpy.exe\" . lint\n"
              "  \"D:/Game/renpy-8.6.2-sdk/renpy.exe\" . test\n" % cid)


if __name__ == "__main__":
    main(sys.argv)
