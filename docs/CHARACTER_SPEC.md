# 角色接入规格（外部角色文件夹 → 本项目角色包）

一句话：**一个角色 = 一个文件夹**。把素材和配置丢给我，跑一条命令就能进游戏，缺的东西脚本会逐条列出来。

```
D:/DownLoad/雪之下雪乃/
    角色配置.json      # 角色数据（字段见下表）
    image/             # 立绘：常态 / 微笑 / 生气 / 战斗
    video/             # 特殊战斗循环动画（webm）
```

```bash
# 1) 先体检（只读，不改游戏）：生成草案到 _import/<id>/ 并打印「缺什么」
python tools/import_character.py "D:/DownLoad/雪之下雪乃"

# 2) 数值节奏想贴近现有手感就先压缩，再生成
python tools/import_character.py "D:/DownLoad/雪之下雪乃" --tempo 0.4

# 3) 确认无误后正式安装（技能会同时登记进 game/data/skills.json）
python tools/import_character.py "D:/DownLoad/雪之下雪乃" --install
renpy.exe . lint && renpy.exe . test
```

装完就是 `game/characters/<id>/`：`character.rpy`（角色表）+ `dialogue.rpy`（剧本草案，台词占位）+
`images/` + `videos/`。**公共文件一行都不用改**——立绘会在 `init 10` 按命名约定自动注册
（`char_<id>` / `_smile` / `_angry`，见 `characters/_registry.rpy` 的 `char_auto_images()`）。

---

## 零、数据只有一处来源（本项目的硬规矩）

| 东西 | 唯一来源 | 角色表能写什么 |
|---|---|---|
| 装备 | `data/equipment.json` | 只能写装备 id（`roster.default_equip`）；没登记的 id 不入库、也不凭空补 |
| 技能（普通 / S技 / 助战 / 特殊战斗） | `data/skills.json` | **只能写 id**：`skills=["sk_xxx"]`、`special="sp_xxx"`、`assist_skill="as_xxx"`、`h_battle.binds[].skill="hb_xxx"` |
| 技能特效 | `data/vfx.json` | **什么都不能写**：特效 id 挂在 `skills.json` 的技能条上（`vfx` / `cutin`），角色表只引技能 id。图 / 尺寸 / 时长 / 关键帧 / 落点全在 vfx.json |
| 道具 | `data/items.json` | 只能写道具 id（任务目标 / 奖励） |
| 等级 | `player.level`（同伴跟主角同级，`ally_level()`） | **不许写** `roster.level` |
| 战斗面板 hp/mp/atk/def | `normal_battle`（1 级基准）+ `ALLY_GROWTH` 成长，统一由 `ally_base()` / `ally_panel()` 算 | 写一次，别在名录里再写一份 |
| 展示三项 spd/crit/endurance | `roster.extra_stats`（`ally_extra()`） | 只写这三项 |
| 道具数值 / 售价 | `data/items.json` 的 `apply` / `price`（`item_value()` / `item_price()`） | 战斗、行囊、商店都从这里取，别手写 50 / 30 |
| 立绘规格 | `CHAR_ART`（`characters/_registry.rpy`） | 不写缩放 / 站位，素材按标准做 |

> **取数只走 `scripts/00_stats.rpy`**：等级 `ally_level()`、面板 `ally_panel()` / `ally_total()`、
> 装备加成 `equip_bonus()`、道具 `item_value()` / `item_price()` / `item_effect_text()`。
> 界面和战斗都调这些函数，不许各自再去翻 character.rpy / equipment.json 重算一遍。

角色**独有**的只有三样：素材文件、台词、村庄站位。技能数值、技能名字、装备数值、等级一律不写在角色文件里。

三处启动自检会把这些违规直接打进日志（`lint` 就能看见）：

- `[skills]` —— 角色引用了 skills.json 里没有的技能 id，或还写着内联技能；
- `[vfx]` —— 技能引用了 vfx.json 里没有的特效 id，或特效的图不存在 / 关键帧不合法（`vfx_audit()`）；
- `[equipment]` —— 默认配装 / 怪物掉落池引用了不存在的装备；
- `[roster]` —— 角色表里还留着 `roster.level` / `roster.base_stats`（会变成第二套数值）；
- `[art]` —— 立绘画布不是 1080×1440 / 960×1400，或素材根本不存在；
- `[items]` —— 任务、奖励、初始背包引用了不存在的道具；
- `[stats]` —— 同一项数值写了两处（比如角色表里又写 `roster.base_stats`，或消耗品没写 `price`）。

---

## 一、配置字段对照（参考 JSON → 本项目）

| 参考字段 | 本项目落点 | 说明 |
|---|---|---|
| `id` | `id` | 只能小写字母 / 数字 / 下划线，字母开头；同时是目录名与 `define` 变量名 |
| `name` / `title` / `color` | `name` / `title` / `color` | 直接沿用；`title` 同时进名录 |
| `description` | `description` | 已带过来，但界面暂无展示位（要展示需指定放在名录哪一栏） |
| `role`（控场 / 高阶挑逗型…） | `role="companion"` | 参考里的 `role` 是性格定位文案，本项目这个字段只区分 `companion` / `npc` |
| `assets.sprites.normal` | `assets.portrait` → `char_<id>` | 主立绘 |
| `assets.sprites.smile` | `assets.portrait_friendly` → `char_<id>_smile` | 亲近表情 |
| `assets.sprites.angry` | `assets.portrait_angry` → `char_<id>_angry` | 生气表情 |
| `assets.sprites.battle_back` | `normal_battle.back_sprite` | 普通战斗出战立绘 |
| （无） | `assets.sprite` | 特殊战斗右侧立绘，默认用微笑立绘 |
| （无） | `assets.avatar` | 名录头像，**自动**用统一窗口从立绘裁 256×256 |
| `stats.max_hp/max_mp/atk/def` | `normal_battle.*` | 当 **1 级基准**（本项目按等级成长另算） |
| `stats.spd/crit/endurance` | `roster.extra_stats.*` | 只是名录展示属性，战斗里不参与计算 |
| `stats.level` | — | **忽略**：同伴等级跟主角走（战斗成长也是按 `player.level` 算的） |
| `stats.tech` | — | 名录属性表没有「技巧」，忽略 |
| `sensitivity`（六部位） | — | 本项目特殊战斗无部位系统，忽略 |
| `combat_skills[]` | `skills.json` 的 `nb_skills` + 角色表写 id | `damage*`→`kind=attack`；`heal*`→`heal`（回复量≈power×20）；`shield`→`shield` |
| `h_battle.skills[]` | `skills.json` 的 `hb_skills` + 角色表 `binds` | 招式本体（名字 / 数值）进 JSON，角色只绑 `skill` + `videos` + `cast_lines` |
| `h_battle.max_satisfaction` | 同名 | 她的满足度槽上限 |
| `h_battle.skills[].mode` | `is_mutual` | `mutual`→双向，`one_way`→单向 |
| `h_battle.skills[].ejac_per_sec` | `tick_ejac` | × 挂机间隔 1.1 秒 |
| `h_battle.skills[].sat_per_sec` | `tick_sat` | 同上 |
| （无） | `player_ejac_burst` | 一次性爆发，按 2 秒的量折算（参考没有这个数） |
| `h_battle.skills[].videos` | `videos/` + `binds[].videos` | 文件名改成 ASCII 后原样复制 |
| `h_battle.skills[].cast_lines/loop_lines` | `binds[].cast_lines` | 两组并进一个池（引擎没有单独循环池） |
| `trigger_lines.*` | `dialogues` 同名 | 直接映射，见下 |
| `trigger_lines.on_player_calm/tease/speed_up` | `on_player_{calm,tease,rush}_low/high` | 参考不分高低，两档共用同一组 |
| `trigger_lines.ejac_high/sat_high` | `player_ejac_50/80`、`self_sat_50/80` | 铺到两个档位 |
| `h_battle.weight` / `unlock_sat` | — | 等权随机；靠「第 3 波 / 射精过半」进入榨取阶段 |
| `base_ejac_pressure` / `skill_switch_interval` / `video_angle_interval` | — | 节奏由玩家出手驱动，不需要 |

> `normal_battle` 里的防御键写成 `def_`（`def` 是 Python 保留字）；`roster.extra_stats` 里也用 `endurance`。
> 名录上的 hp/mp/atk/def 直接取 `normal_battle` 按等级成长后的值，**不再另存一份**。

---

## 二、必须补齐的 9 项

参考配置只覆盖「数值 + 台词」，下面这些是**本项目角色包必需、但参考格式里没有**的：

| # | 缺的东西 | 现状（自动补 / 必须你给） |
|---|---|---|
| 1 | **名录条目**（称号、驻地、好感、羁绊文案） | 自动：`title` 沿用、`location` 填「待定」；**羁绊文案要你给** |
| 2 | **初始配装**（武器 / 护甲 / 饰品 / 圣物各 1 件） | 自动：从 `data/equipment.json` 每槽挑品级最低的一件；**要按定位换** |
| 3 | **入队方式** | 自动：村庄里说话即入队（`village_<id>` 调 `roster_join`）；要条件就照第四节加一条入队任务 |
| 4 | **村庄站位**（在哪、画面 x） | 自动：广场 `x=0.5`，**会和现有 NPC 重叠，要你定** `loc` 与 `x` |
| 5 | **特殊战斗背景**（`battle_bg`） | 自动 `shop`；**要你按剧情挑**（`shop` / `gate` / `square` / `forest`）。站位不用你管 |
| 6 | **S 技（CP 奥义）** | 参考没有就留空（走通用兜底）；想补就在参考里加 `special_skill`，生成器会登记进 skills.json |
| 7 | **两个台词组**：`on_player_salve_low/high`（草药反制）、`rematch_start`（输了以后再来） | 留空不会报错，只是这两处气泡不说话 / 用开场词顶替 |
| 8 | **助战技能** | 自动：登记一条 `as_<id>_assist`（第一招名字 + 威力 15） |
| 9 | **剧情台词**（相遇、开场、胜负） | 自动生成占位剧本，**台词得按她性格重写** |

数值上还有一条要确认：参考给的若是高级面板（比如 Lv5 的 `max_hp 150`），本项目按「1 级基准 + 每级成长」算，
直接当基准用她前期会偏强；节奏上参考每秒增长常常比艾琳快很多，建议 `--tempo 0.4` 左右。

---

## 三、素材规格（一套标准，所有角色共用）

代码里只有一套参数（`CHAR_ART`），**每个角色都按同一标准出图**；不合规就改素材，不给某个角色单独挪位置。

| 素材 | 数量 | 规格（硬要求） | 命名（装进项目后） |
|---|---|---|---|
| 常态立绘 | 必填 | **1080×1440** 透明 PNG；头顶落在 y=127、脚底落在 y=1394 | `char_<id>_normal.png` |
| 微笑立绘 | 建议 | 同上 | `char_<id>_smile.png` |
| 生气立绘 | 可选 | 同上 | `char_<id>_angry.png` |
| 出战立绘 | 必填 | **960×1400** 透明 PNG；同一比例（头顶 8.82%、脚底 96.81%） | `char_<id>_back.png` |
| 名录头像 | 自动 | 256×256，由标准化后的立绘按**固定窗口**裁出 | `avatar.png` |
| 招式动画 | 按招式 | webm，等比塞进 1400×800 的动画区，不裁不拉伸 | `<技能id>_<序号>.webm`（导入器自动改名，**必须 ASCII**） |

导入器已经把素材按标准归一化（等比缩放到「头顶—脚底」正好等于标准跨度、水平居中、脚底贴线）。
老素材或手改过的图，跑一次体检：

```bash
python tools/asset_frame.py                 # 只体检，列出每个人差多少 + 写 asset_manifest.json
python tools/asset_frame.py --fix --avatar   # 归一化 + 按固定窗口重裁头像（原图备份到 images/_original/）
```

---

## 四、入队条件（想加门槛就照这个抄）

入队门槛统一用 **`item` 类任务 + 角色剧本交付**，不要另写计数器——任务日志、
头顶 `!` / `?` 标记、进度显示都是现成的。范例是雪之下雪乃的「5 瓶治疗药水」：

```python
# ① scripts/10_quests.rpy 的 QUEST_DB 里加一条，giver 写她的 id
Quest("q_join_yukino", "雪之下的条件", "yukino", "side",
      "任务日志里的描述",
      [dict(kind="item", target="potion", need=5, text="治疗药水")],
      dict(exp=40)),

# ② characters/<id>/dialogue.rpy：先接任务，够数再交付入队
if quest_is_done("q_join_yukino"):          # 兜底：交付过但没入队
    $ roster_join("yukino", 10)
elif quest_ready("q_join_yukino"):
    menu:
        "把东西递过去":
            $ _ok, _lv, _rw = quest_turn_in("q_join_yukino")   # 扣素材 + 发奖励
            $ roster_join("yukino", 10)                        # 入队（好感 +10）
        "「再等一等。」":
            pass
elif quest_is_active("q_join_yukino"):
    yukino "「[quest_progress_text(quest_get('q_join_yukino'))]。」"
else:
    # 第一次见面：谈条件 + quest_accept
```

三条注意事项：
- `roster_join(cid, 好感加成)` 会顺手把她的初始配装穿上，不用自己 `equip_new_instance`；
- 好感初值写在角色表 `roster.affection`，**入队加成另算**（雪之下 10 + 10 = 20）；
- 奖励关（特殊战斗）与入队彻底解耦：`hb_start_battle` 对未入队角色直接 return；
- **没入队就不会出现在冒险者名录里**（`roster_ids()` 只收已入队的同伴），她要靠村庄里那次对话进队。

---

## 五、装完必查

1. `renpy.exe . lint` —— 干净（不报红，五类自检都没有输出）
2. `python tools/asset_frame.py` —— 不合规 0 张
3. 进游戏：村庄里能看见她 → 对话一次入队 → 名录出现她的卡（立绘与别人同高、四槽有初始装备）
4. 「陪我练一场」：右侧立绘站位不挡按钮，招式动画能播，两条槽都在涨
5. 名录里卸一件她的装备：行囊里还能找到（不能凭空消失）
6. 村口 / 广场站了 3 人以上时：立绘自动缩到 0.46 均分站位，没有互相压住
7. 名录等级与状态页、战斗面板三处**显示同一个 Lv.**（跟主角同级）

已接入的范例：`game/characters/yukino/`（雪之下雪乃）。她的 `flow_yukino` 用例覆盖了
「注册 → 村口三人站位 → 接条件 → 药水不够被拒 → 交付入队 → 名录两张卡 → 奖励关」整条链路。
