# 04_h_battle.rpy —— 特殊战斗（战斗 H）：通用流程
#
# 这个文件只有「机制」，没有任何具体角色的内容：
#   · 她的技能、台词、动画、立绘、站位全部来自 game/characters/<id>/character.rpy；
#   · 换角色（或加角色）不需要改这里。
#
# 设计要点：
#   · 严格回合制，一人一手：玩家出手一次 → 中央动画立刻停住，画面只留立绘，
#     她把台词说完（HB_TURN_DELAY = 1 秒）→ 换下一支动画还手一次（从头播）+ 一次性爆发；
#   · 这段演出期间（HB_TURN_LOCK）按钮锁定、点不动，所以没法靠连点把她压住；
#   · 玩家不出手，她就绝不再主动出招——她的技能动画会一直循环「持续」着，
#     只有自然增长在慢慢爬，所以干等也会输（只是慢）；
#   · 一个技能可以挂多支动画、多句台词，每次出招各随机抽一支/一句，
#     所以同一个技能看几次也不重样；
#   · 主角属性决定下限：忍耐 → 降低所有快感涨幅；技巧 → 提高爱抚效率；
#     精力 → 射精条上限（能扛几轮）。

init python:

    import time

    HB_CHARM_MAX = 3          # 奖励关进度：入队后每赢一场推进一段（不影响入队）

    HB_TICK_TIME = 1.1        # 挂机自然增长间隔（秒）
    HB_PULSE_TIME = 0.2       # 界面心跳：每 0.2 秒核对一次真实时间
    HB_TURN_DELAY = 1.0       # 玩家出手后，先停动画让她把台词说完的时长
    HB_TURN_LOCK = 1.5        # 这一段里玩家按钮锁定，防连点
    HB_LEECH_WAVE = 3         # 第几波之后进入「榨取」阶段
    HB_LEECH_EJ = 50          # 或者射精条过半也进入榨取

    HB_RESIST_BASE = 30.0     # 忍耐换算基数：resist = 30 / (30 + 忍耐)
    HB_GUARD_SEC = 3.5        # 冷静后的抗压时长
    HB_GUARD_MULT = 0.5       # 抗压期间涨幅打几折
    HB_RUSH_SEC = 3.5         # 加速后的狂飙时长
    HB_RUSH_MULT = 1.8        # 狂飙期间自然增长倍率
    HB_SALVE_SEC = 6.0        # 草药反制的药效时长
    HB_SALVE_MULT = 2.5       # 药效期间她自然满足度的倍率
    HB_LEECH_MULT = (1.5, 1.5, 1.6)   # 榨取阶段：爆发 ej / 爆发 sat / 自然增长

    HB_MAX_W, HB_MAX_H = 1400, 800   # 动画最大可用尺寸：只等比缩，不裁剪不拉伸

    # 右侧立绘站位：**所有角色共用这一套**。
    # 立绘按 CHAR_ART 统一标准制作（头顶 8.82%、脚底 96.81%），所以谁都不需要单独调 zoom；
    # 角色表里再写 seat 也会被忽略 —— 素材不合规就去 tools/asset_frame.py 归一化。
    HB_CHAR_SEAT = dict(x=0.885, zoom=0.72, yoffset=171)

    # ---------------- 玩家的指令 ----------------
    # 只有机制与效果，反应台词属于角色，放在角色的 dialogues 里：
    # on_player_calm_low / on_player_calm_high / on_player_tease_* / on_player_rush_* / on_player_salve_*
    HB_ACTIONS = [
        dict(id="calm", label="冷静忍耐", sub="降压 + 抗压",
             ej=-9, sat=-1, guard=True),
        dict(id="tease", label="揉胸挑逗", sub="稳推满足度",
             ej=1.0, sat=4, sat_tech=0.35),
        dict(id="rush", label="加速迎合", sub="双槽狂飙",
             ej=5.0, sat=8, rush=True),
        dict(id="salve", label="草药反制", sub="放大她的满足",
             ej=0.0, sat=0, salve=True),
    ]

    # ---------------- 动画尺寸预计算 ----------------
    # 每个技能可以挂多支 webm，这里一次性读好原生分辨率并算好显示尺寸，
    # 运行时只管挑一支来播，不会每次出招都去读文件头。

    def hb_webm_size(fn, limit=1 << 18):
        """读 webm 头部拿原生分辨率，不依赖 ffmpeg。读不到返回 None"""
        containers = {0x1A45DFA3, 0x18538067, 0x114D9B74, 0x1549A966,
                      0x1654AE6B, 0xAE, 0xE0, 0xE1, 0x1254C367}
        try:
            f = renpy.loader.open_file(fn, "rb")
            b = f.read(limit)
            f.close()
        except Exception:
            return None

        def read_id(i):
            first = b[i]
            length, mask = 1, 0x80
            while length <= 8 and not (first & mask):
                mask >>= 1
                length += 1
            return int.from_bytes(b[i:i + length], 'big'), i + length

        def read_size(i):
            first = b[i]
            length, mask = 1, 0x80
            while length <= 8 and not (first & mask):
                mask >>= 1
                length += 1
            val = first & (mask - 1)
            for k in range(1, length):
                val = (val << 8) | b[i + k]
            return val, i + length

        out = {}
        stack = [(0, len(b))]
        while stack:
            start, end = stack.pop()
            i = start
            while i < end - 2:
                try:
                    eid, ni = read_id(i)
                    size, nj = read_size(ni)
                except Exception:
                    break
                if nj > end:
                    break
                bend = min(nj + size, end)
                if eid in containers:
                    stack.append((nj, bend))
                elif eid in (0xB0, 0xBA):
                    out[hex(eid)] = int.from_bytes(b[nj:bend], 'big')
                i = bend

        w, h = out.get("0xb0"), out.get("0xba")
        return (w, h) if (w and h) else None

    def hb_fit(w, h):
        """等比缩到动画区内，最多缩不放（横屏竖屏都保持原比例）"""
        if not w or not h:
            return None
        scale = min(HB_MAX_W / float(w), HB_MAX_H / float(h), 1.0)
        return (max(1, int(w * scale)), max(1, int(h * scale)))

    _hb_sizes = {}
    for _cid in CHAR_ORDER:
        for _sk in char_h_skills(_cid):
            _sk["kind"] = char_skill_kind(_sk)
            _sk["videos_full"] = char_skill_videos(_cid, _sk)
            _sk["sizes"] = {}
            for _v in _sk["videos_full"]:
                if _v not in _hb_sizes:
                    _native = hb_webm_size(_v)
                    _hb_sizes[_v] = hb_fit(*_native) if _native else (560, 800)
                _sk["sizes"][_v] = _hb_sizes[_v]


# ---------------- 战局状态 ----------------

default hb_npc = None
default hb_result = None          # None / "win" / "lose"
default hb_wave = 1               # 她爆发到第几波
default hb_skill = ""             # 当前技能 id
default hb_video = ""             # 当前正在播的动画（完整路径）
default hb_react = ""             # 她当前的对白（右侧气泡）
default hb_guard_until = 0.0      # 抗压到期时间戳
default hb_rush_until = 0.0       # 加速到期时间戳
default hb_salve_until = 0.0      # 草药药效到期时间戳
default hb_charm = 0              # 当前这场奖励关的进度缓存（场上角色的值）
default hb_charm_by = {}          # cid -> 奖励关进度（每个同伴各记各的，互不影响）
default hb_fold = False           # 左侧操作栏是否收起
default hb_movie_off = False      # 中央动画是否停住（玩家出手后先停，等她说完台词再播）
default hb_movie_seq = 0          # 每次出招重建一次 Movie，保证从头开始播
default hb_movie_name = ""        # 当前显示用的 image 名
default hb_tick_at = 0.0          # 上一次自然增长的时间戳
default hb_cast_at = 0.0          # 上一次技能爆发的时间戳
default hb_next_cast_at = 0.0     # 她下一次出招的时间戳：只有玩家出手后才会被排上
default hb_lock_until = 0.0       # 玩家输入锁定到什么时候（她的回合演出中）
default hb_state_text = ""        # 面板上的状态行
default hb_seen = set()           # 已经弹过哪些阈值台词
default hb_last_lose = False      # 上次挑战是不是输了（再战时她更亲昵）


init python:

    # ---------- 属性换算 ----------

    def hb_ej_max():
        """射精条上限：精力越高越能扛"""
        return int(player.max_pleasure)

    def hb_resist():
        """忍耐换算成受击折扣：10 → 0.75，20 → 0.60，40 → 0.43"""
        return HB_RESIST_BASE / (HB_RESIST_BASE + max(0, player.endurance))

    def hb_tech():
        """技巧换算成爱抚效率"""
        return 1.0 + max(0, player.technique) / 100.0

    def hb_cid():
        return hb_npc.id if hb_npc is not None else ""

    def hb_sat_max():
        """她这条满足度槽的上限 —— 转调数值总入口"""
        return sat_max_of(hb_cid())

    def hb_now():
        return time.time()

    def hb_can_act():
        """现在轮到玩家没有：未分胜负，且不在她的回合演出里"""
        return (hb_result is None) and hb_npc is not None and hb_now() >= hb_lock_until

    def hb_turn_hint():
        """面板上提示当前是谁的回合"""
        if hb_result:
            return ""
        if hb_now() < hb_lock_until:
            return "她的回合……"
        return ""

    def hb_guard_on():
        return hb_now() < hb_guard_until

    def hb_rush_on():
        return hb_now() < hb_rush_until

    def hb_salve_on():
        return hb_now() < hb_salve_until

    def hb_is_leech():
        """后半段：第 3 波之后，或者射精条已经过半"""
        return hb_wave >= HB_LEECH_WAVE or player.pleasure >= HB_LEECH_EJ

    # ---------- 技能表（来自角色配置） ----------

    def hb_skills():
        return char_h_skills(hb_cid())

    def hb_skill_by_id(sid):
        sk = char_h_skill(hb_cid(), sid)
        if sk is not None:
            return sk
        lst = hb_skills()
        return lst[0] if lst else dict(id="", name="", kind="solo",
                                       videos_full=[], sizes={},
                                       player_ejac_burst=0, self_sat_burst=0,
                                       tick_ejac=1.0, tick_sat=0.3)

    def hb_current_skill():
        return hb_skill_by_id(hb_skill)

    def hb_random_skill():
        """随机换一支，不跟她上一招重复；终结技只在榨取阶段才出"""
        lst = [sk for sk in hb_skills()
               if (not sk.get("finisher")) or hb_is_leech()]
        pool = [sk for sk in lst if sk["id"] != hb_skill]
        if not pool:
            return lst[0] if lst else hb_current_skill()
        return renpy.random.choice(pool)

    def hb_skill_label():
        """面板上的「温热草油手交（单向挑逗）」"""
        sk = hb_current_skill()
        tag = "榨取" if hb_is_leech() else HB_KIND_NAME.get(sk["kind"], "")
        return "%s（%s）" % (sk["name"], tag)

    def hb_wrap(s):
        """台词统一包上「」，配置里就不用重复写字括号"""
        if not s:
            return ""
        return s if s.startswith("「") else "「%s」" % s

    # ---------- 数值 ----------

    def hb_add_ej(v):
        player.pleasure = max(0.0, min(float(hb_ej_max()), player.pleasure + v))

    def hb_add_sat(v):
        if hb_npc is None:
            return
        hb_npc.h_pleasure = max(0.0, min(float(hb_sat_max()), hb_npc.h_pleasure + v))

    def hb_check_threshold():
        """跨过 50% / 80% 时弹一句局势台词（每条只弹一次）"""
        global hb_react
        if hb_npc is None:
            return False
        keys = (("ej", 0.5, "player_ejac_50"),
                ("ej", 0.8, "player_ejac_80"),
                ("sat", 0.5, "self_sat_50"),
                ("sat", 0.8, "self_sat_80"))
        for i, (key, frac, dkey) in enumerate(keys):
            if i in hb_seen:
                continue
            if key == "ej":
                val = player.pleasure / float(hb_ej_max())
            else:
                val = hb_npc.h_pleasure / float(hb_sat_max())
            if val >= frac:
                line = char_h_line(hb_cid(), dkey)
                if line:
                    hb_seen.add(i)
                    hb_react = line
                    return True
        return False

    def hb_check():
        global hb_result, hb_react, hb_charm, hb_movie_off
        if hb_result:
            return hb_result
        # 胜负优先，免得刚好跨过阈值时把结算延后一跳
        if hb_npc is not None and hb_npc.h_pleasure >= hb_sat_max():
            hb_result = "win"
            hb_charm = min(HB_CHARM_MAX, hb_charm + 1)
            hb_charm_by[hb_npc.id] = hb_charm
            hb_react = char_h_line(hb_cid(), "player_victory")
            hb_movie_off = False      # 收尾别停着一块空白
            return hb_result
        if player.pleasure >= hb_ej_max():
            hb_result = "lose"
            hb_react = char_h_line(hb_cid(), "player_defeat")
            hb_movie_off = False
            return hb_result
        hb_check_threshold()
        return hb_result

    # ---------- 她出招 ----------

    # Movie 不能运行时用 renpy.image 注册（只能在 init 块里），所以改成
    # 「按出招序号缓存 displayable」：序号一变就是新对象，画面自然从第一帧重新播。
    _hb_movie_cache = {}

    def hb_movie_restart():
        """她换招：出招序号 +1，下一次渲染会拿到一个全新的 Movie（同素材也会重播）"""
        global hb_movie_seq, hb_movie_name
        hb_movie_seq += 1
        hb_movie_name = "hb_live_%d" % hb_movie_seq

    def hb_movie_size():
        sk = hb_current_skill()
        return sk["sizes"].get(hb_video) or (560, 800)

    def hb_movie_disp():
        """当前该显示的动画；同一个序号内始终返回同一个对象，不会每 0.2 秒重播"""
        key = (hb_movie_seq, hb_video)
        d = _hb_movie_cache.get(key)
        if d is None:
            for k in [k for k in _hb_movie_cache if k[0] < hb_movie_seq - 3]:
                del _hb_movie_cache[k]
            # group：同一组的视频切换时，新视频首帧没解码好之前先沿用上一帧，
            # 免得中间那一下露出透明底（也就是肉眼看到的「闪」）
            if hb_video:
                d = Movie(play=hb_video, loop=True, size=hb_movie_size(), group="hb_movie")
                _hb_movie_cache[key] = d
            else:
                d = Solid("#00000000", xysize=(560, 800))
        return d

    def hb_enemy_cast(first=False):
        """她主动出招：随机换一支动画、随机挑一句台词，一次性推高两条槽。
        first=True 用开场那一招"""
        global hb_wave, hb_skill, hb_video, hb_react, hb_cast_at, hb_state_text, hb_next_cast_at
        global hb_movie_off
        if hb_result:
            return
        cid = hb_cid()
        sk = hb_current_skill() if first else hb_random_skill()
        hb_skill = sk["id"]
        # 同一个技能挂了几支动画，就随机挑一支（尽量不跟上一支重样）
        hb_video = char_pick_video(cid, sk, hb_video)
        # 台词说完，动画从这一招的第一帧开始播
        hb_movie_restart()
        hb_movie_off = False

        leech = hb_is_leech()
        ej_m, sat_m, _ = HB_LEECH_MULT
        ej = float(sk.get("player_ejac_burst") or 0) * hb_resist()
        sat = float(sk.get("self_sat_burst") or 0)
        if leech:
            ej *= ej_m
            sat *= sat_m
        if hb_guard_on():
            ej *= HB_GUARD_MULT

        hb_add_ej(ej)
        hb_add_sat(sat)

        pool = sk.get("leech_lines") or sk.get("cast_lines") or []
        hb_react = hb_wrap(renpy.random.choice(pool) if pool else "")
        hb_state_text = "第 %d 波：%s" % (hb_wave, sk["name"])
        hb_cast_at = hb_now()
        hb_wave += 1
        # 出完这一手就把出招权交回玩家：她不会自己排下一招
        hb_next_cast_at = 0.0
        hb_check()

    # ---------- 挂机自然增长 ----------

    def hb_natural_tick():
        """不操作也会涨：双方进度按当前技能的 tick 同步缓慢爬升"""
        if hb_result:
            return
        leech_m = HB_LEECH_MULT[2] if hb_is_leech() else 1.0
        rush_m = HB_RUSH_MULT if hb_rush_on() else 1.0
        guard_m = HB_GUARD_MULT if hb_guard_on() else 1.0
        salve_m = HB_SALVE_MULT if hb_salve_on() else 1.0

        sk = hb_current_skill()
        hb_add_ej(float(sk.get("tick_ejac") or 1.0) * hb_resist()
                  * leech_m * rush_m * guard_m)
        hb_add_sat(float(sk.get("tick_sat") or 0.3) * leech_m * rush_m * salve_m)
        hb_check()

    # ---------- 界面心跳：用真实时间驱动，不受点击打断 ----------

    def hb_pulse():
        global hb_tick_at, hb_next_cast_at, hb_lock_until
        if hb_result or hb_npc is None:
            return
        now = hb_now()
        if hb_tick_at <= 0:
            hb_tick_at = now

        changed = False
        guard = 0
        while now - hb_tick_at >= HB_TICK_TIME and guard < 12:
            hb_tick_at += HB_TICK_TIME
            hb_natural_tick()
            changed = True
            guard += 1
            if hb_result:
                break

        # 轮到她了：只有玩家出手后排队的那一次；玩家不动，她就不再出招
        if not hb_result and hb_next_cast_at > 0 and now >= hb_next_cast_at:
            hb_enemy_cast()
            changed = True

        # 她的回合演完了，按钮解锁（要重绘一次，否则界面还是灰的）
        if hb_lock_until > 0 and now >= hb_lock_until:
            hb_lock_until = 0.0
            changed = True

        if changed:
            renpy.restart_interaction()

    # ---------- 玩家指令 ----------

    def hb_do(action_id):
        """玩家出手：立刻结算自己的效果，然后把回合交给对方（她马上还手）"""
        global hb_react, hb_guard_until, hb_rush_until, hb_salve_until, hb_state_text
        global hb_lock_until, hb_next_cast_at, hb_movie_off
        if not hb_can_act():
            return          # 她的回合演完之前，点也没用
        act = None
        for a in HB_ACTIONS:
            if a["id"] == action_id:
                act = a
                break
        if act is None:
            return

        now = hb_now()
        hb_add_ej(act["ej"] * hb_resist() if act["ej"] > 0 else act["ej"])
        sat = float(act["sat"])
        sat += float(act.get("sat_tech", 0.0)) * player.technique
        hb_add_sat(sat)
        if act.get("guard"):
            hb_guard_until = now + HB_GUARD_SEC
        if act.get("rush"):
            hb_rush_until = now + HB_RUSH_SEC
        if act.get("salve"):
            hb_salve_until = now + HB_SALVE_SEC

        # 她按自己的满足度换一套反应：过半就换成动情那组
        high = bool(hb_npc and hb_npc.h_pleasure >= hb_sat_max() * 0.5)
        line = char_action_lines(hb_cid(), action_id, high=high)
        if line:
            hb_react = line
        hb_state_text = act["label"]

        # 先停掉中央的循环动画：这一秒是她的台词时间，画面只留立绘和气泡
        hb_movie_off = True
        hb_check()

        if hb_result:
            hb_movie_off = False        # 已经分出胜负，就别停着一块空白
        else:
            # 把回合交出去：先把台词说完（HB_TURN_DELAY），她才还手、动画才重新开始播
            hb_next_cast_at = now + HB_TURN_DELAY
            hb_lock_until = now + HB_TURN_LOCK
        renpy.restart_interaction()

    def hb_prepare(npc_id):
        """开场：双槽清零、奖励关进度保留，她先出手"""
        global hb_npc, hb_result, hb_wave, hb_skill, hb_video, hb_react, hb_fold
        global hb_guard_until, hb_rush_until, hb_salve_until
        global hb_tick_at, hb_cast_at, hb_state_text, hb_seen
        global hb_next_cast_at, hb_lock_until, hb_movie_off, hb_charm
        hb_npc = npc_db[npc_id]
        # 奖励关进度按角色分开记：打她的和解她的互不干扰
        hb_charm = hb_charm_by.get(npc_id, 0)
        hb_npc.h_pleasure = 0.0
        player.pleasure = 0.0
        hb_result = None
        hb_wave = 1
        hb_react = ""
        hb_guard_until = 0.0
        hb_rush_until = 0.0
        hb_salve_until = 0.0
        hb_tick_at = 0.0
        hb_cast_at = 0.0
        hb_next_cast_at = 0.0
        hb_lock_until = 0.0
        hb_state_text = ""
        hb_seen = set()
        hb_fold = False
        hb_movie_off = False
        hb_video = ""

        # 开场先手：角色配置里 opening_skill 指定的那一招（没写就取第一支）
        lst = hb_skills()
        opener = char_h_skill(npc_id, char_h(npc_id).get("opening_skill") or "")
        if opener is None:
            opener = next((sk for sk in lst if sk.get("opening")), lst[0] if lst else None)
        if opener is None:
            return
        hb_skill = opener["id"]
        hb_enemy_cast(first=True)
        # 开场第一句说挑衅话，而不是技能台词
        hb_react = char_h_line(npc_id, "battle_start") or hb_react

    def hb_unlock_text():
        """奖励关说明：她已经入队，胜负只影响这一场的表现"""
        if hb_charm >= HB_CHARM_MAX:
            return "奖励关已全部体验过。"
        return "入队后的奖励关，胜负都不影响她是否跟随你。"


# ---------------- 剧本入口（角色无关） ----------------

label hb_start_battle(npc_id):

    # 特殊战斗是入队后的奖励关：还没入队就不该开打
    if not npc_db[npc_id].is_recruited:
        return

    $ hb_prepare(npc_id)

    # 角色自己的开场白（characters/<id>/dialogue.rpy 里的 hb_intro_<id>）
    if renpy.has_label("hb_intro_" + npc_id):
        call expression "hb_intro_" + npc_id

    call screen hb_battle_screen

    if hb_result == "win":
        $ hb_last_lose = False
        if renpy.has_label("hb_win_" + npc_id):
            call expression "hb_win_" + npc_id
    else:
        $ hb_last_lose = True
        if renpy.has_label("hb_lose_" + npc_id):
            call expression "hb_lose_" + npc_id

    return
