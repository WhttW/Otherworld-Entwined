# SDD · 软件设计文档（含换机续作指南）

> 项目：**异世界：纠缠**（Otherworld-Entwined） v0.2.0  
> 引擎：Ren'Py 8.6.2　｜　分辨率：1920×1080　｜　语言：简体中文  
> 最后更新：2026-12-11

**这份文档解决的问题**：换一台电脑、或者隔几周回来接着写时，不用重新摸一遍代码。  
读法建议：**换机只看第 12 章**；继续开发看第 5~8 章；改代码前先扫一眼第 9 章的坑。

---

## 0. 最重要的一件事（换机前必看）

```bash
cd <项目根>            # 就是本文件所在目录的上一级
git status --porcelain
```

截至本文档生成时，这个仓库的情况是：

| 项目         | 状态                                                     |
| ---------- | ------------------------------------------------------ |
| 远端         | `origin  https://github.com/WhttW/Otherworld-Entwined` |
| 分支         | `dev`                                                  |
| 已有提交       | `0469926 游戏名更新` 等 3 个                                  |
| `game/` 目录 | **未跟踪（?? game/）—— 所有游戏代码从未提交过**                        |

也就是说：**现在换电脑、或者把仓库 clone 到新机器，只能拿到 README，代码一行都没有。**  
换机前必须先把 `game/`、`docs/`、`启动游戏.bat`、`.gitignore` 提交并推送。详细步骤见第 12 章。

---

## 1. 项目速览

边境小村「托兰」的异世界冒险。第一章已实现的可玩闭环：

```
主菜单 → 开场旁白（黑屏→醒来→自白）
      → 家（睡觉回满+自动存档）
      → 村中心广场（首次进入触发艾琳登场旁白）
      → 和艾琳说话 → 切磋 → 收服（进入 recruited_npcs）
      → 杂货铺（买药水）
      → 村口 → 走进森林外围 → 普通回合制战斗
      → 胜利结算（经验/金币/掉落）→ 回村口 → 循环
```

| 数值锚点 | 值                                                 |
| ---- | ------------------------------------------------- |
| 主角初始 | Lv1，HP160 / MP60 / ATK24 / DEF10                  |
| 升级曲线 | `max_exp = int(100 * level ** 1.5)`（README 锁定，勿改） |
| 升级成长 | HP+15 / MP+8 / ATK+4 / DEF+2 / 体力+5，并回满 HP·MP     |
| 伤害公式 | `max(1, int(atk * 倍率 - def_))`                    |
| 重击   | 15 MP，倍率 1.8                                      |
| 药水   | 恢复 50 HP，售价 30 金，初始 1 瓶                           |
| 战败惩罚 | 损失 `min(gold, max(10, gold*10%))` 金币，回满状态         |



---

## 2. 环境与工具链

> **本文档不写死任何盘符。** 路径统一用两个占位符：
>
> - `` `<SDK>` `` = 你机器上 Ren'Py SDK 的目录（里面有 `renpy.exe`）
> - `` `<项目>` `` = 本仓库根目录（里面有 `game/`），即 `docs/` 的**上一级**
>
> 每台机器、每个解压位置都不一样，照抄别人文档里的 `E:\...` 是换机后最常见的第一步失败。

| 项目 | 值 | 说明 |
|---|---|---|
| Ren'Py SDK | `` `<SDK>` `` | **不在仓库里**，换机必须单独装 |
| SDK 版本 | 8.6.2.26112614 | 版本差异不大时可用新版本，`.rpyc` 会自动重编译 |
| 项目根 | `` `<项目>` `` = 本文件所在目录的上一级 | 进去应直接看到 `game/` |
| 中文字体 | `game/fonts/SourceHanSansLite.ttf` | 从 `SDK/sdk-fonts/` 拷来的，**已在仓库内**，换机不用重装 |
| 存档目录 | Windows：`%APPDATA%\RenPy\OtherworldEntwined-1`<br>Linux/macOS：`~/.renpy/OtherworldEntwined-1` | 由 `config.save_directory` 决定，改它会丢旧存档 |

常用命令（`` `<SDK>/renpy.exe` `` 换成实际路径；Windows 下注意用引号包住带空格的路径）：

```bash
# 直接运行游戏（跳过启动器）—— Windows 上最省事的是双击项目根的 启动游戏.bat
"<SDK>/renpy.exe" "<项目>"

# 静态检查（改完代码先跑这个）
"<SDK>/renpy.exe" "<项目>" lint

# 自动化冒烟测试（约 15 秒，必须 PASSED）
"<SDK>/renpy.exe" "<项目>" test

# 打包成可分发的 exe（约 200~300MB，产出在 dist/）
"<SDK>/renpy.exe" "<项目>" distribute
```

> **`renpy.exe` 不带参数 = 打开 Ren'Py 启动器，不是游戏。** 必须把项目目录作为第一个参数传进去。  
> 项目根的 `启动游戏.bat` 会自动找 SDK（见 12.2），双击即可，不需要改文件。

---

## 3. 目录结构

```
Otherworld-Entwined/
├── 启动游戏.bat              # 双击直接进游戏（内部：renpy.exe "%~dp0."）
├── README.md                 # 项目需求与规范（原始需求文档）
├── .gitignore
├── docs/
│   ├── SDD.md                # 本文档：设计 + 换机指南
│   └── 素材清单.md            # 美术/音频交付规格（尺寸、命名、优先级）
├── game/
│   ├── options.rpy           # 项目配置：标题、版本、存档目录、转场、打包规则
│   ├── gui.rpy               # GUI 尺寸/配色/字体（1920 基准）
│   ├── screens.rpy           # Ren'Py 标准界面：主菜单/存档/设置/对话框
│   ├── guisupport.rpy        # gui.scale() 的实现（这里做了 1.5 倍缩放）
│   ├── testcases.rpy         # 自动化测试用例
│   ├── gui/                  # GUI 图片素材（Ren'Py 模板生成）
│   ├── fonts/                # 思源黑体 Lite
│   ├── images/{bg,char,cg,ui}    # 通用美术素材（背景 / 怪物 / UI）
│   ├── characters/<id>/      # 角色包：character.rpy 数据 + dialogue.rpy 剧本
│   │                         #          + images/（立绘、名录头像）+ videos/（特殊战斗动画）
│   ├── characters/_registry.rpy    # 角色注册中心（唯一入口，init -100）+ 立绘自动注册（init 10）
│   ├── characters/_equipment.rpy   # 名录共用装备仓库（16 件，init -95）
│   ├── audio/{bgm,sfx,voice} # 音频
│   └── scripts/
│       ├── 01_assets.rpy     # 资源层：图像定义 + 缺图回退
│       ├── 02_player_data.rpy# 数据层：Player / SpecialNPC / 全局状态
│       ├── 03_normal_battle.rpy  # 普通战斗（逻辑 + UI）
│       ├── 04_h_battle.rpy   # 特殊战斗：回合数值 + 剧本入口
│       ├── 05_story.rpy      # 游戏入口 + 开场剧情
│       ├── 06_village.rpy    # 场景数据表 + 导航界面 + 导航主循环
│       ├── 07_ui_cn.rpy      # 界面中文化
│       ├── 08_village_events.rpy # 状态页 / 杂货铺 / 艾琳 / 出村战斗
│       ├── 09_ui_style.rpy   # 样式总库（面板 / 按钮 / 进度条 / 文字）
│       ├── 10_quests.rpy     # 任务系统（数据表 + 引擎 + 任务日志）
│       ├── 11_npcs.rpy       # NPC 数据表与各人对话 label
│       ├── 12_sp_battle_screen.rpy # 特殊战斗界面（布局见 6.3）
│       ├── 13_roster.rpy     # 冒险者名录：配装状态 + 属性/战力计算
│       └── 14_roster_screen.rpy    # 冒险者名录界面（总览 / 详情 / 换装，见 6.8）
└── tests/screenshots/        # 开发期截图（已被 .gitignore 忽略）
```

---

## 4. 分层与依赖方向

```
05_story  ──► 06_village ──► 08_village_events ──► 03_normal_battle
    │             │                  │                    │
    │             └──► 07_ui_cn      └──► 04_h_battle ─────┤
    └──────────────────────────────────────────────────► 02_player_data
                                                             ▲
                                       01_assets ───────────┘（只被引用，不反向依赖）
```

| 层   | 文件                  | 职责                                | 依赖          |
| --- | ------------------- | --------------------------------- | ----------- |
| 资源层 | `01_assets`         | 图像定义、占位回退、角色 Character 对象         | 无           |
| 数据层 | `02_player_data`    | Player / SpecialNPC 类、全局状态        | 无           |
| 战斗层 | `03_normal_battle`  | 敌人图鉴、伤害、回合、结算、战斗 UI               | 02          |
| 收服层 | `04_h_battle` + `12_sp_battle_screen` | `hb_start_battle(npc_id)`：回合数值 + 特殊战斗界面 | 02/09 |
| 入口层 | `05_story`          | `label start`、开场剧情                | 06          |
| 场景层 | `06_village`        | VILLAGE 数据表、导航界面、导航循环             | 02          |
| 事件层 | `08_village_events` | 各地点交互、状态页、商店                      | 02/03/04/06 |
| 文案层 | `07_ui_cn`          | `translate None strings` 中文化      | 无           |

原则：**06 只管「去哪里」和「触发什么」，事件内容一律放 08**；加新地点只改 06 的数据表 + 一张背景图，不写逻辑。

---

## 5. 数据结构（属性名锁定，严禁重命名）

### 5.1 `Player`（`02_player_data.rpy`）

| 分组         | 字段                                                                        |
| ---------- | ------------------------------------------------------------------------- |
| 基础         | `name` `level` `exp` `max_exp` `gold`                                     |
| 普通战斗面板     | `hp` `max_hp` `mp` `max_mp` `atk` `def_`                                  |
| H 战斗面板（预留） | `stamina` `max_stamina` `pleasure` `max_pleasure` `technique` `endurance` |
| 方法         | `gain_exp(amount) -> bool`（返回是否升级）、`full_restore()`                       |

> `def_` 末尾下划线是因为 `def` 是 Python 关键字，**不要改名**。

### 5.2 `SpecialNPC`

| 分组       | 字段                                                                  |
| -------- | ------------------------------------------------------------------- |
| 基础       | `id` `name` `affection`(0~100) `is_recruited`                       |
| 助战       | `assist_skill_name` `assist_power`                                  |
| H 战斗（预留） | `h_pleasure` `h_max_pleasure` `h_videos`（`{体位: "movies/xxx.webm"}`） |
| 方法       | `recruit()`：置 `is_recruited=True`，好感 +30（上限 100）                    |

### 5.3 全局状态（都用 `default`，保证存档/回滚正常）

| 变量               | 类型                      | 说明                          |
| ---------------- | ----------------------- | --------------------------- |
| `player`         | `Player`                | 主角实例                        |
| `npc_db`         | `dict[str, SpecialNPC]` | `elin`（初始）/ `yukino`（交付药水入队） |
| `recruited_npcs` | `list[str]`             | 已入队 id，战斗「同伴助战」读它；默认值 `initial_party_ids()` |
| `inventory`      | `dict[str, int]`        | 目前只有 `"potion"`             |
| `item_info`      | `dict[str, (名, 描述)]`    | 道具文案                        |
| `village_loc`    | `str`                   | 当前地点 id                     |
| `village_flags`  | `dict[str, bool]`       | `elin_met` / `shop_visited` |
| `roster_equip`   | `dict[str, dict]`       | `cid -> {槽位: 装备实例 uid}`     |
| `equipment_bag`  | `list[dict]`            | 装备实例仓库 `{uid, item, quality, source, bound}` |
| `equipment_seq`  | `int`                   | 掉落实例 uid 自增序号                |
| `hb_charm`       | `int`                   | 当前这场奖励关的进度（场上角色的缓存） |
| `hb_charm_by`    | `dict[str, int]`        | `cid -> 奖励关进度`，每个同伴各记各的 |

---

## 6. 系统设计

### 6.1 场景导航（`06_village.rpy`）

地点用数据表描述，**加地点只加一条数据**：

```python
VILLAGE = {
    "home":   {"name": "家",         "bg": "bg_home",   "desc": "...", "exits": ["square"]},
    "square": {"name": "村中心广场", "bg": "bg_square", "desc": "...", "exits": ["home", "shop", "gate"]},
    "shop":   {"name": "杂货铺",     "bg": "bg_shop",   "desc": "...", "exits": ["square"]},
    "gate":   {"name": "村口",       "bg": "bg_gate",   "desc": "...", "exits": ["square"]},
}
```

主循环（`label village_loop`）是一个「界面 → 分发 → 回到界面」的死循环：

```
call screen village_screen(village_loc)
        │  界面只返回两种元组：
        │    ("move", 目标地点id)   ← 右下角「前往 XXX」
        │    ("act",  动作名)       ← 左下角本地交互 / 查看状态
        ▼
if kind == "move":  village_loc = arg; call village_on_enter(arg)
else:               call village_do(arg)
        ▼
jump village_loop
```

- 界面里**没有任何游戏逻辑**，只有 `Return(("kind", arg))`；
- `village_on_enter` 处理「首次进入某地点」的一次性剧情（如广场遇艾琳旁白）；
- `village_do(action)` 是事件分发表，`status` / `sleep` / `shop` / `elin` / `forest`。

### 6.2 普通战斗（`03_normal_battle.rpy`）

状态机：`nb_phase ∈ {player, victory, defeat, flee}`（另有 `idle` 初值）。

```
nb_start_battle:
    nb_prepare("forest")        ← 生成敌人 + 排阵型，phase=player
    while nb_phase == "player":
        call screen nb_battle_screen
    if nb_phase == "victory": call nb_settle_victory
    elif nb_phase == "flee":  call nb_settle_flee
    else:                     call nb_settle_defeat
    return
```

**结算为什么在界面里做**：指令按钮是 `Function(nb_act, ...)`，点下去伤害立刻算、血条立刻动；
`nb_act` 只负责「这一下打出去」，把回合推进留给界面上的 `timer nb_wait action Function(nb_after_action)`。
`nb_wait` = 本回合特效时长（没特效给 0.12s 顿帧），所以**特效放完敌人才还手**。
`nb_busy` 在特效播放期间锁住所有输入按钮。

**为什么用 `while` + `call screen`，而不是在函数里 `renpy.jump`**：  
`init python` 里的函数用 `renpy.jump` 跳出会打乱 call 栈（曾导致「打完战斗掉回主菜单」）。  
现在的写法里，函数只改状态，由 label 层决定流程；胜负判定后界面自己 `Return(nb_phase)` 退出。

其它要点：

| 机制          | 实现                                                                              |
| ----------- | ------------------------------------------------------------------------------- |
| 自动战斗        | 界面里 `timer 0.6 repeat True action Return("auto")`；`auto` 会按敌人血量在普攻/重击间选         |
| 敌人成长        | `nb_make_enemy`：按 `player.level - base.lv` 提升 HP/EXP/金币（×1.18/级）与 ATK/DEF       |
| 敌人图鉴        | `NB_ENEMY_TABLE` 按 `data/monsters.json` 的 `area` 自动分桶（6.10）                                |
| 助战          | 读 `recruited_npcs[0]`，伤害 `atk*0.3 + assist_power`（×0.9），同时回 `assist_power*2` HP |
| 掉落          | 40% 概率掉 1 瓶药水                                                                   |
| MP 不足 / 无药水 | 直接 return，**不消耗回合**，只改 `nb_log` 提示                                              |

**同伴的战斗数据全部来自角色表**（`characters/<id>/character.rpy` 的 `normal_battle`），
`03_normal_battle.rpy` 里没有任何按角色名写死的立绘或技能表：

| 字段 | 用途 | 取用函数 |
| --- | --- | --- |
| `back_sprite` | 出战站位立绘（也可写 `assets.back_sprite`） | `char_nb_sprite(cid)` → `nb_ally_sprite(npc)` |
| `max_hp / max_mp / atk / def_` | 1 级基准面板，往上按 `NB_ALLY_GROWTH`（HP+16、MP+5、ATK+4、DEF+2 每级）成长 | `char_nb(cid)` → `nb_ally_base(cid, level)` → `nb_ally_panel(npc)` |
| `assist_skill` | 助战技（状态页 / 村庄对话） | `char_assist(cid)` |
| `skills` | MP 技，`kind = attack / heal / shield`，含 `cost / power / heal / desc` | `char_nb_skills(cid)` → `nb_ally_skills(npc)` |
| `special` | S技（CP 奥义），含 `cp / power / desc` | `char_nb_special(cid)` → `nb_ally_special(npc)` |

名录里的「战斗技能与S技」也由同一份 `skills / special` 生成（`char_combat_skill_rows`），
所以改技能只改角色表一处，战斗表现、状态页与名录说明永远一致。新增同伴不必改任何公共脚本。

**立绘也不用改公共文件**：`characters/_registry.rpy` 的 `char_auto_images()`（`init 10`）按命名约定
自动注册 `char_<id>` / `char_<id>_smile` / `char_<id>_angry`（`assets.image` 可改基础名），
`01_assets.rpy` 里手写过的名字优先、不会被覆盖。

**外部角色一键接入**：`tools/import_character.py "<角色文件夹>" [--install]` 读
`角色配置.json` + `image/` + `video/`，缩图、裁头像、映射两套战斗数值，生成 `character.rpy` 与剧本草案，
并打印「缺什么」清单；字段对照与素材规格见 `docs/CHARACTER_SPEC.md`。

> **技术债**：`nb_start_battle` 里区域写死 `"forest"`，`nb_prepare` 默认参数也是 `"forest"`。  
> 将来做多区域时改成 `nb_start_battle(area="forest")` 并让 `08` 传参。

### 6.2.1 敌人阵型与技能特效

**阵型（`NB_FORMATIONS`，`03_normal_battle.rpy`）**：敌人 1 / 2 / 3 只时各一套固定站位，
每格五个数：`cx`（中心 x）、`ypos`（脚下 y）、`w`·`h`（立绘显示尺寸）、`plate_y`（头顶名牌 y）。

```
1 只：1120 / 196 / 395×280 / plate 76
2 只：900 / 290 / 262×186 / plate 170    1420 / 226 / 350×250 / plate 106
3 只：720 / 306 / 240×170 / plate 186    1080 / 276 / 282×200 / plate 156    1440 / 246 / 324×230 / plate 126
```

规则是「近大远小、由左下向右上排」，第三只最靠右上。`nb_foe_slot(foe)` 按 `len(nb_enemies)` 取阵型、
按 `foe.pos` 取第几格。**界面和特效都不写坐标**：敌人按钮的 `xpos/ypos/xysize`、名牌、命中落点全部从这一张表推出来，
要调整站位只改表。敌人死亡不重排（避免尸体位置跳）。

**目标选择**：点立绘（整块 `button`，`alt "锁定 <名>"`）或点头顶名牌（`alt "选择目标 <名>"`）都切 `nb_target_index`；
面板左上显示「攻击目标：XXX」，选中敌人牌匾上方浮一个 `▼ 目标`。单体技打目标，`target="all"` 打全场。

**特效数据流**：

```
data/vfx.json（唯一来源）            00_vfx.rpy（加载 / 插值 / 落点）        03_normal_battle.rpy（挂到画面）
  file / size / dur / blend   ──►  vfx_spec / vfx_base_size / vfx_dur  ──►  nb_play_vfx(vid, pos)
  keys[{t,zoom,alpha,rot,x,y}] ──►  _vfx_value_at / _vfx_anim            ──►  screen nb_vfx_item
  pos（比例）                  ──►  vfx_pos（→ 整数像素）                 ──►  show_screen(_tag, _layer=screens)
```

- `keys` 的 `t` 是 0~1 进度，`zoom/alpha/rot/x/y` 逐帧线性插值后过 `smoothstep` 缓动；
  动画由 `Transform(function=...)` 按 **`time.time()` 真实时间**推进，界面重绘/重放不会让动画重头再来。
- 技能在 `skills.json` 里只写 id：`vfx`（命中特效）、`cutin`（奥义横幅）；`target="all"` 时落点取 `nb_group_pos()`。

| 技能字段（`skills.json`） | 含义 |
| --- | --- |
| `vfx` | 命中特效的 vfx id |
| `cutin` | 奥义横幅的 vfx id（`kind: cutin`，S技专用，先放横幅再放命中特效） |
| `target` | `one` 单体（默认）/ `all` 全体 |
| `heal_party` | 全体回复量（`sp_nature_revival` 用，回复不与伤害混算） |
- 一支特效 = 一个独立 screen（`nb_vfx_item`，`zorder 999`，layer `screens`）。**不要在战斗界面里 `add` 动态 displayable**：
  `call screen` 的界面刷新会重建 displayable，动态加的会被缓存吃掉，画面一片空。
- 自检：`vfx_audit()`（`init 10`）校验图存在、`keys` ≥ 2 帧且 `t` 递增末帧为 1.0、技能引用的 id 存在。

> **踩坑（必看）**：Ren'Py 的位置属性里 **`float` 一律按「屏幕比例」解释**（`0.63` = 63%），只有 `int` 才是像素。
> `vfx_pos()` 曾经返回 `(1209.6, 540.0)`，被当成 1209.6 倍屏宽 → 特效整支被推出画面。
> 所以 `vfx_pos()` 末尾统一 `int(round())`；`flow_vfx` 里有断言把这条钉住。

### 6.3 特殊战斗（`04_h_battle.rpy` + `12_sp_battle_screen.rpy`）

入队后的**奖励关**：艾琳是初始角色（`roster.starting=True`，开局就在队里，入队走对话），
特殊战斗不再作为收服条件，胜负只影响这一场的表现与奖励关进度，不改队伍。
以下界面沿用 `特殊战斗.jpeg` 排布：

```
┌───────────────────────── 艾琳 满足度 ▰▰▰▱ (右上) ─┐
│  ┌ 操作 ┐                                          │
│  │挣脱束缚│         ┌────────────┐                  │
│  │忍耐防卫│         │  webm 居中 │            ┌ 她 ┐ │
│  │反客为主│         │  （无边框）│            │对白│ │
└─────────────── 主角 射精值 ▰▰▱ (底部正中) ─────────┘
```

**两条槽就是两条血条**：
- 艾琳「满足度」`npc.h_pleasure` 0→100：填满 = 这一场你赢（奖励关进度 +1）
- 主角「射精值」`player.pleasure` 0→100：填满 = 你输（可再来，不影响入队）

**回合**：她先出一招（`HB_SKILLS` 里随机抽，且不与上一招重复，动画在正中直接播放、不套边框），
两条槽同时上涨，幅度 `射精 5+回合` / `满足 3+回合//3`——越拖越吃亏。

**三个操作**（`HB_ACTIONS`）：

| 操作 | 射精值 | 满足度 | 主动权 |
| --- | --- | --- | --- |
| 挣脱束缚 | -4 | +2 | +1（上限 3） |
| 忍耐防卫 | -10 | 0 | -1 |
| 反客为主 | +6 | +8 + 6×主动权 | 清零 |

所以「攒主动 → 反客为主」才是赢法；纯忍耐只是拖时间，最后会被递增的招式磨死。

**她怎么说话**：玩家出手时不写旁白，改成她立绘头顶（画面右上、动画右侧）弹一块对话框
（`images/ui/bubble.png`，由 `D://DownLoad//对话框.png` 裁边 + 镜像 + 缩到 500×213，尾巴朝右下指向她），
显示她对你这一手的反应（角色 `dialogues` 里的 `on_player_<指令>_low/high` 随机取一句）；
每回合开场则显示她出招时的台词（该技能的 `cast_lines` 随机取一句）。战斗结束后对话框自动收起，
让位给结算面板。

**动画尺寸**：`hb_webm_size()` 直接读 webm 的 EBML 头拿原生分辨率（不依赖 ffmpeg），
再 `hb_fit()` 等比缩进 1400×800 的动画区（**只缩不放**，横屏竖屏都保持原比例），
直接居中播放，**不套边框、不加标题牌**。换片子不用改布局。

> 技能表跟着角色走：`game/characters/<id>/character.rpy` 里的 `h_battle.skills`。
> 一个技能可挂多支动画（`videos`）和多句台词（`cast_lines`），出招时各随机抽一支/一句；
> 素材放 `characters/<id>/videos/`，配置里只写文件名。
> 通用流程全在 `scripts/04_h_battle.rpy`，加人不用改公共脚本；入口仍是 `hb_start_battle(npc_id)`，
> 但只对已入队角色开放（奖励关），未入队会直接返回。

### 6.4 存档

| 时机 | 实现                                                   |
| -- | ---------------------------------------------------- |
| 睡觉 | `renpy.force_autosave(take_screenshot=False)`（自动存档槽） |
| 手动 | Ren'Py 自带存档界面（已中文化）                                  |
| 读档 | 主菜单「读取存档」                                            |

注意：`config.save_directory = "OtherworldEntwined-1"` —— **改这个字符串等于换存档目录，旧存档会「消失」**。  
换机时如果想把存档一起带走，拷 `%APPDATA%\RenPy\OtherworldEntwined-1\` 整个目录。

### 6.5 界面中文化

`07_ui_cn.rpy` 用 `translate None strings:` 覆盖 Ren'Py 内置英文（Start/Load/Save/Preferences…）。  
新增界面文字如果来自 `screens.rpy` 的 `_("...")`，在这里补一条 `old`/`new` 即可。

### 6.6 任务系统（`10_quests.rpy`）

任务是一张数据表 `QUEST_DB`，引擎只认 objective 的 `kind`：

| kind | 判定 | 用在哪里 |
| --- | --- | --- |
| `kill` | `quest_kills[敌人名]`（`target=None` 则读 `"__any__"`） | 讨伐任务 |
| `item` | `inventory[道具id]`，交付时按 `need` 数量扣除 | 收集/素材任务 |
| `level` | `player.level` | 等级门槛类 |
| `battle` | `quest_battles` | 「打 N 场」类 |

状态只存 **一个字典**：`quest_states[qid] = "active" / "done"`，没有记录 = 未接取。  
「可交付」不落存档，每次由 `quest_obj_lines()` 实时算 —— 所以不会出现「进度存了但素材被卖掉」的不一致。

**同伴的入队条件也走任务**：`q_join_yukino`（`item` 类，治疗药水 ×5）由雪之下本人发布，
剧本里先 `quest_accept`，够数后 `quest_turn_in` 扣素材、再由 `roster_join` 入队。
好处是进度自动进任务日志、她头顶自动挂 `!` / `?`，不用另写一套「收集计数」。

```
quest_accept(qid)   → states=active，未追踪时自动追踪
quest_ready(qid)    → 全部目标达成
quest_turn_in(qid)  → 扣素材 / 发金币·经验·道具 / states=done / 自动追踪后续任务
```

**战斗接线**：`nb_settle_victory` 里按顺序做三件事 —— 发经验 → `nb_roll_drops()`（素材掉落）→
`quest_record_victory(nb_enemies)`（累计击杀）。顺序不能反：先发经验，`quest_victory_lines()` 里
「升级了」和「任务推进了」才不会打架。

**界面**：`quest_log_screen` 左列表（进行中 → 可接取 → 已完成）+ 右详情（描述/目标进度/奖励/接取·交付·追踪）。
村庄左上角另有「追踪任务」浮窗，只显示当前追踪的那一条。

### 6.7 NPC 与头顶标记（`11_npcs.rpy`）

一个地点可以站多个 NPC，靠数据摆位：

```python
NPC_PLACEMENT = {
    "square": [dict(id="elin",  act="elin",  x=0.36, img=...),
               dict(id="chief", act="chief", x=0.68, img=...)],
    "shop":   [dict(id="shopkeeper", ...), dict(id="reception", ...)],
    "gate":   [dict(id="smith", ...),      dict(id="villager", ...)],
}
```

`x` 是画面宽度上的比例位（0~1），立绘统一 `zoom 0.56`（高约 806px）站在底部；
进对话时换成 `npc_stand`（`zoom 0.70`，高 1008px，对应素材清单里的 1000px 基准）。

**三个人以上自动让位**：`village_layout(loc_id)` 把该地点的人按 `x` 排序后均匀铺开，
并把立绘缩到 `0.46`（三人）/`0.40`（四人），间距固定 0.26 —— 数据里的 `x` 只表示
「想站哪一侧」，加新同伴不会再和原有人物压在一起。村口现在是 铁匠 / 雪之下 / 薇拉 三人。

头顶标记由 `npc_quest_marker(npc_id)` 算出来，三张图（`images/ui/icons/quest_*.png`，160×160）：

| 标记 | 条件 |
| --- | --- |
| `!` `quest_avail` | 该 NPC 有 `quest_can_accept` 的任务 |
| `?` `quest_busy` | 有进行中 / 可交付的任务 |
| 红心 `quest_recruit` | 特殊 NPC 尚未收服（艾琳） |

优先级 `!` > `?` > 红心；悬停时标记让位给名牌。村庄顶部任务图标右上角也挂一枚 `!`（`quest_has_attention()`）。

---

### 6.8 冒险者名录（`13_roster.rpy` + `14_roster_screen.rpy`）

未入队的同伴也会出现在名录里，但显示为「待入队」：装备槽不可点、属性只有基准值、
右侧进度条换成「在<驻地>找她谈条件即可入队」；入队后才生成她的初始配装实例。

村庄顶部「冒险者名录」按钮 → `village_do("roster")` → `call screen roster_screen`。
版式与数据取自 `D:/DownLoad/code_artifact.html`（冒险者名录 · 角色详情与换装面板）：

- **角色面板数据**：写在各角色包的 `roster=dict(...)` 里（`title` / `location` / `level` /
  `base_stats` / `default_equip` / `bond_traits` / 好感度 / 收服度 / `order` / `starting`）。
  技能页不在这里另写，直接由 `normal_battle.skills / special` 生成（6.2）。
  `roster_ids()` 取所有填了 `roster` 的角色并按 `order` 排序，公共脚本不写死角色名。
- **入队**：`roster.starting=True` 表示初始角色，`build_npc_db()` 开局把它落到
  `npc_db[cid].is_recruited`，`default recruited_npcs = initial_party_ids()` 同步队伍名单。
  以后新增角色在对话里调 `roster_join(cid)` 即可入队（登记运行时状态 + 默认穿戴），不需要打赢特殊战斗。
  名录的状态与装备只认运行时 `npc_db`，不会再出现「显示已入队、战斗却没同伴」的错位。
- **装备仓库**：16 件装备来自 `game/data/equipment.json`（只存装备主数据）；
  槽位、属性、品级与战力权重是固定规则，写死在 `00_equipment.rpy`；掉落物 id 跟着怪物走（6.10）。
  仓库列的是**全部拥有的装备实例**：身上穿着的、换下来的、初始配装、战斗掉落的，
  只要实例还在就一定看得到，正穿着的由界面标「已穿戴」。角色自带的初始装备标 `bound=True`，
  仅用于来源标注（界面显示「自带」），换下后照样留在仓库里，不会消失。
- **头像**：`characters/<id>/images/avatar.png`，由 HTML 里的 DiceBear 链接
  `https://api.dicebear.com/9.x/adventurer/png?seed=<seed>&backgroundColor=<bg>&radius=12&size=256`
  下载，5 张分别对应 `EileenHerbalist / KaelKnight / LilithRogue / MiaSorceress / LunaValkyrie`；
  不自行绘制素材。UI 边框、按钮、进度条沿用 `game/images/ui/` 已有木质暗金素材。
- **状态**：`default roster_equip = {}`，`roster_equipped(cid)` 只在**首次访问**时按该角色
  `default_equip` 初始化（初始装备默认穿戴），之后槽位里的值就是权威状态 —— `None` 表示被她卸下，
  不会被默认配装顶回去；未入队角色不生成初始装备。由 Ren'Py 存档直接持久化；
  `roster_stats(cid)` 计算基础值 + 装备加成、总战力与装备战力。
  能否入队只读 `npc_db` 的实时 `is_recruited`，`roster.starting` 只是开局初始值。
- **交互**：三列卡片网格（一行三张，人多自动换行）→ 点卡片进详情 → 点槽位筛选仓库 →
  选装备看属性差值 → 确认更换 / 卸下 / 恢复默认配装；另有「战斗技能 / 羁绊」子页（单人不显示头像快切）。
  未入队角色的槽位不可操作，显示「尚未入队」。

### 6.9 装备系统（`data/equipment.json` + `00_equipment.rpy` + `13_roster.rpy` + `03_normal_battle.rpy`）

- **数据 / 规则分开**：`equipment.json` 只有 `items`（`id / name / slot / tier / desc / stats`），
  加装备、调装备数值只改这个 JSON。槽位表（4 个）、属性表（7 项）、战力权重、品级倍率
  是**全系统共用的固定规则**，写死在 `00_equipment.rpy` —— 改它们等于改规则，不该由数据文件散着决定。
  掉落物也不在装备表里，跟着怪物走（见 6.10）。
- **装备只能来自 JSON（硬规则）**：`equip_exists(iid)` 是唯一的来源判定，`equip_new_instance()` 只接受
  `equipment.json` 里登记过的 id，没登记就返回 `None`、一件都不生成。角色表 `roster.default_equip`
  写错 id 时槽位保持空（`_equip_default_uid()` 返回 `None`），怪物掉落池混进无效 id 时掷点直接跳过。
  启动时 `equip_audit()` 会扫一遍角色配装 / 怪物掉落池 / 存档实例，发现问题只写日志、不拦启动；
  `flow_equipment` 断言它必须为空。
- **品级纯倍率**：N ×1.0 / R ×1.25 / SR ×1.6 / SSR ×2.1。`item.stats` 记的是该装备设计档位 `tier`
  的数值，掉成别的品级时按 `mult(掉落品级) / mult(设计档位)` 等比换算 —— 所以艾琳的初始配装数值完全不变，
  同一件「月光草木杖」掉成 N / SR 就是弱化 / 强化版。
- **实例制**：`default equipment_bag = []` 每件是 `{uid, item, quality, source, bound}`；
  `roster_equip[cid][slot]` 存 uid 而不是模板 id。默认配装的 uid 固定为 `def_<cid>_<slot>`，
  老存档里存模板 id 的槽位迁移成 `old_<cid>_<slot>`，配装不会丢。每次掉落都是新实例（同名不合并）。
  `bound=True` 的实例是角色自带初始装备：和掉落装备一样是常驻实例，只多一个「自带」来源标注，
  换下 / 被顶替后仍完整保留，可以随时穿回。
- **掉落**：素材走 `NB_ENEMY_DROP`，装备走 `EQUIP_DROP_POOLS`（键 = 怪物名 / `__default__`），
  两张表都由 `data/monsters.json` 生成（见 6.10）。`equip_roll_battle_drops(nb_enemies)` 逐只怪掷一次、
  入库并返回实例视图，结算时 `equip_drop_label()` 生成 `{color}【SSR】苍穹誓约圣枪{/color}` 这样的富文本播报。
- **接入战斗**：`nb_ally_panel(npc)` = `nb_ally_base(cid, 等级)`（角色表 1 级基准 + 等级成长）
  + `roster_stats(cid)["bonus"]`，
  HP / MP / ATK / DEF 全部吃装备加成；换装后下一场战斗立刻生效（上限变低时当前值同步压到新上限，
  不会留下换装前的虚高血量）。
- **仓库界面**：按品级倒序排列，行首 `【SSR】` 品级标签、行尾品级名 + `已穿戴` 标记；
  试穿面板给出与当前装备的逐项差值。

### 6.10 怪物图鉴（`data/monsters.json` + `00_monsters.rpy` + `03_normal_battle.rpy`）

- **一份 JSON 管怪物全部信息**：`id / name / area / lv / hp / atk / def / exp / gold /
  sprite / sprite_battle / desc`，加怪只要往 `monsters` 数组里加一条，战斗表按 `area` 自动分桶，
  脚本不用改。
- **掉落物 id 写在怪物条目里**，分两块：
  - `drops.materials`：`[{id, chance}]`，背包素材（`slime_gel` / `herb` / `potion` …），
    战斗结束由 `nb_roll_drops()` 按概率掷，直接进 `inventory`；
  - `drops.equipment`：`{chance, items[], weights{}}`，装备 id 池 + 掉落概率 + 品级权重，
    由 `equip_roll_battle_drops()` 掷成独立实例入库。
  因此「掉什么」跟着怪物定义走，装备表只负责装备本身长什么样、值多少。
- **默认池**：`default_drops` 给没配 `drops` 的怪（包括测试里的临时木桩）兜底，
  未知敌人不会因为没有掉落表而报错。
- **成长**：JSON 里是 `lv` 基准值，`nb_make_enemies()` 按主角等级差 `gap` 放大
  （`hp/exp/gold` × `1+0.18·gap`、`atk` +2/级、`def` +1/级），同一只怪在高等级下自然变强。
- **派生视图**：`NB_ENEMY_TABLE`（按区域）、`NB_ENEMY_DROP`（素材）、`EQUIP_DROP_POOLS`（装备）
  都是启动时从 JSON 建出来的运行表，测试可临时替换某一项来固定掉落结果。

---

### 6.11 行囊 / 背包（`data/items.json` + `15_bag.rpy` + `16_bag_screen.rpy`）

- **两类东西、一种条目**：行囊里既有普通道具（消耗品 / 材料 / 任务品，主数据在 `data/items.json`），
  也有装备实物（`equipment_bag` 里的实例，见 6.9）。`bag_entries()` 把两者摊平成同一种 dict
  （`key / kind / name / category / rarity / effects / qty / slot / worn_by`），界面只认条目。
- **道具 JSON 字段**：`id / name / category（consumable·material·quest）/ rarity（N~SSR）/
  desc / effects[[标签, 数值]] / apply{hp,mp}（使用时真生效）/ giftable + affection（可赠予）/
  from_quest（接取该任务时自动入包）`。加道具只加一条，`item_info` 由 `build_item_info()` 从同一份数据生成，
  任务日志、掉落播报、行囊详情读到的名字永远是同一个。
- **固定规则写死**：分类页顺序、排序方式、稀有度配色（与装备品级共用 `EQUIP_QUALITIES`）都在 `15_bag.rpy`。
  搜索只按名字匹配（`bag_query` 直接绑输入框，改动即重画）。
- **不重复展示没有的东西**：仓库里没有数量为 0 的道具；装备则是「有一个实例就有一条」，
  初始配装（`bound=True`，界面标「初始配装」）和掉落装备一样常驻行囊 —— 卸下不会凭空消失，
  被新装备顶替的旧装备也仍然留在列表里。
- **操作**：`bag_do(mode, key, tid)` 统一分发，结果写进 `store.bag_msg` 并 `restart_interaction()`：
  - `use`：对主角（`player.hp/mp`）或已入队同伴（`nb_sync_ally()` 后的 `bt_hp/bt_mp`）用药，
    满血不消耗；
  - `gift`：可赠予材料 → 同伴好感度 +`affection`，道具扣 1；
  - `equip` / `unequip`：走 `roster_equip_item()` / `roster_unequip()`，与名录同一套配装状态。
- **界面**：严格照 `D:/DownLoad/code_artifact (2).html` 的扁平样式（不用游戏里原来的雕花木框）：
  深木渐变整屏底、1px 金色描边面板 + 3px 暗圈、物品行左侧 3px 品级色带、纯文字分类页 + 2px 金色下划线、
  右侧检视面板（属性与效果明细 → 描述 → 当前穿戴 → 操作按钮）、底部浮出的操作提示条（2.5 秒自动消失）。
  这些 CSS 规则由 **`tools/gen_bag_ui.py`** 烤成九宫格 PNG 放在 `game/images/ui/bag/`
  （`panel / panel_fill / inset / row / row_hover / row_sel / btn_gold / btn_dark / field / tab_on / toast / bg_wood`）。
  标题字体是参考文件里那套 **Noto Serif SC**，按参考文件的 Google Fonts 网址下载到
  `game/fonts/NotoSerifSC-Bold.ttf`，只在行囊界面用（其余界面仍是 `SourceHanSansLite`）。

---

## 7. 素材接入机制

所有图像都经 `01_assets.rpy` 的两个函数：

```python
art_bg(path, color, title, note, tpos, npos)     # 背景：有图用图，没图用「带标注色块」
art_sprite(path, color, title, note, size)       # 立绘：同上
```

- 判定用 `renpy.loadable(path)`，**文件不存在不报错**，直接回退；
- 占位色块上印着「场景背景 A：家 / 1920 × 1080　bg_home.png」，进游戏一眼能看出缺什么；
- 战斗背景的标注通过 `tpos=(0.05,0.60)` 挪到左下，避开居中的敌人立绘。

**角色素材两条硬约定**（`tools/import_character.py` 会自动满足，手工加角色要自己守）：
- 立绘按 `char_<id>` / `_smile` / `_angry` 命名，`char_auto_images()`（`init 10`）自动注册，
  不用改 `01_assets.rpy`；头像 `avatar.png` 由立绘上部裁 256×256（名录 50×50 与快切栏用）。
- 特殊战斗视频**必须 ASCII 文件名**：`<技能id>_<序号>.webm`。中文文件名会触发 lint 警告，
  打包/换平台时容易读不到；导入器现在会顺手重命名并改写配置里的 `videos`。

尺寸/命名/优先级全部在 **`docs/素材清单.md`**，摘要：

| 类别        | 规格                          | 数量                                         |
| --------- | --------------------------- | ------------------------------------------ |
| 场景背景      | 1920×1080，PNG-24            | 6（A 家 / B 广场 / C 杂货铺 / D 村口 / E 森林 / F 战斗） |
| 角色立绘      | 1080×1440，PNG-32 透明         | 6 文件（主角 1、艾琳 3 表情、小怪 2）                    |
| 村庄 NPC 立绘 | 1080×1440，PNG-32 透明（原图 1752×2336，已压） | 5（村长/店主/铁匠/薇拉/诺拉）            |
| 任务图标      | 160×160，PNG-32 透明（原图 2048×2048，已压）   | 3（! 可接 / ? 进行中 / 红心 可收服）        |
| 战斗H视频     | 1920×1080，5.0s，VP9 webm，无音轨 | 先 1 个                                      |
| BGM / SFX | ogg                         | 3 / 6                                      |

---

## 8. 测试与验证

`game/testcases.rpy` 的 `default` 用例跑完整链路；`game/dev_flows.rpy` 里另有 13 个流程用例
（含 `flow_roster` / `flow_equipment` / `flow_bag` / `flow_yukino`）、
`game/dev_selftest.rpy` 有 1 个单元自检用例，全量 `test` 共 15 个（约 85 秒）。`default` 链路：

```
开始游戏 → 家睡觉 → 广场（艾琳第一次登场）→ 和艾琳说话 → 切磋收服
→ 状态页 → 杂货铺 → 村口 → 森林战斗（自动战斗）→ 回村
```

通过标准：`Status: PASSED`，且 `lint` 无错误。

**新增用例的写法**（Ren'Py 测试语句）：

```
testcase mycase:
    $ _test.transition_timeout = 0.05
    click "开始游戏"
    advance until screen "village_screen"
    click "前往 杂货铺"
```

**给测试加断言/日志**时注意：`screenshot "xxx.png"` 是**基准图比对**，  
文件已存在就逐像素对比，不一致直接 FAILED 并写出 `.new.png` / `.diff.png`。  
所以视觉检查不要写进 `default` 用例——临时加一个独立 testcase，跑完删掉，并同步删掉基线图。

---

## 9. 踩坑清单（改代码前扫一眼）

| 坑                                     | 现象                     | 正确做法                                                 |
| ------------------------------------- | ---------------------- | ---------------------------------------------------- |
| `renpy.exe` 不带参数                      | 打开的是启动器，不是游戏           | 必须传项目目录；或双击 `启动游戏.bat`                               |
| 在项目目录里「新建 Ren'Py 项目」                  | 生成嵌套模板，玩起来「对话两句回标题」    | 不要在项目内建项目                                            |
| `init python` 函数里 `renpy.jump`        | call 栈错乱，战斗结束掉回主菜单     | 函数只改状态，流程交给 label                                    |
| 变量没写 `default`                        | 存档/回滚时报 `NameError`    | 所有战斗/场景状态都 `default nb_*`                            |
| `gui.init(1920,1080)` 但不改 `gui.scale` | 全界面元素变小、快捷菜单挤成一团       | `guisupport.rpy` 里 `scale(n)` 改成 `int(round(n*1.5))` |
| 字体缺字                                  | 显示成空心方框（U+00B7「·」就没有）  | 别用「·」，换「：」；或用完整版思源黑体                                 |
| 在项目上下文跑 `generate_gui`                | 报 `store.gui.asian` 错误 | 该命令只能由启动器调用                                          |
| 文件名/路径不一致                             | 素材不生效，仍是色块             | 严格按 `docs/素材清单.md` 的路径与文件名                           |
| `text` 语句里用 `[` 拼字符串                    | 报 `NameError: name 'xxx' is not defined`（方括号被当成文本插值） | 改用全角括号或 `%` 格式化 |
| `Function(...)` 调的函数返回非 `None`           | 界面直接结束（`call screen` 返回），后续点击全部超时 | 这类函数一律不返回值，只调 `renpy.restart_interaction()` |

---

## 10. 已知限制与技术债


| # | 问题 | 影响 | 建议 |
|---|---|---|---|
| 1 | `03_normal_battle.rpy` 约 275 行（逻辑+UI 同文件） | 违反「每文件 ≤200 行」约定 | 拆出 `03b_battle_ui.rpy` |
| 2 | 战斗区域写死 `forest` | 加区域要改代码 | 改成参数化 |
| 3 | 森林不是独立地点 | 村口直接触发战斗，没有「走进森林」的过程 | 加 `forest` 到 VILLAGE 表 |
| 4 | 无 BGM / 音效 | 静音游戏 | 按素材清单补 |
| 5 | 全部画面是占位色块 | 还没「像游戏」 | 按素材清单补图 |
| 6 | H 战斗系统是空壳 | 只有收服分支 | 第二阶段实现 webm 循环 |
| 7 | 只有 1 个可收服 NPC | 内容偏少 | 继续加 `npc_db` 条目 |
| 8 | 存档只有自动存档槽 | 手动存档依赖 Ren'Py 默认界面 | 够用，暂不动 |

---

## 11. 下一步候选（按性价比排序）

1. **森林做成独立地点**：`VILLAGE` 加 `forest`，`exits` 连 `gate`；进森林再触发战斗。
   涉及 `06_village.rpy`（数据 + 界面分支）、`08_village_events.rpy`。约 30 行。
2. **战斗区域参数化**：`nb_start_battle(area)`，为多区域做准备。约 10 行。
3. **补素材**：按 `docs/素材清单.md` 的 P0（6 张背景）→ P1（立绘）。
4. **加音频通道**：`play music "audio/bgm/bgm_village.ogg"` 挂在进入地点处。
5. **第二个可收服 NPC**：验证 `npc_db` 扩展性与助战选人逻辑（现在固定取 `recruited_npcs[0]`）。
6. **战斗H 第二阶段**：先做「播放 1 个 webm + 快感条」，再扩体位状态机。

---

## 12. 换电脑续作指南（照做即可）

### 12.1 换机前（旧电脑）

```bash
cd <项目根>          # 例：cd ~/Otherworld-Entwined 或 cd D:/code/Otherworld-Entwined
git add -A
git commit -m "第一章：村庄场景 + 战斗 + 素材规格文档"
git push origin dev
```

**确认这三件事**，否则新机器上一定缺东西：

1. `git status` 里 `game/` 不再是 `??`；
2. `git log` 能看到刚才的提交；
3. `git push` 没报鉴权错误（GitHub 需要 PAT 或已登录的凭据管理器）。

> 不想用 git 也行：直接把整个项目文件夹拷到 U 盘/网盘，**放哪个盘哪个目录都行**，
> 代码里没有任何写死的路径依赖。
> **排除** `game/cache/`、`game/saves/`、`*.rpyc`、`log.txt`、`sdk_path.txt`（都能自动重新生成）。

### 12.2 新电脑上

1. **装 Ren'Py SDK**：官网下载 8.6.x（与 8.6.2 同大版本即可），**解压到任意目录**
   （`D:\renpy-8.6.2-sdk`、`C:\Users\你\Downloads\renpy-8.6.2-sdk` 都行，不需要和旧机一致）。
2. **拿代码**：`git clone https://github.com/WhttW/Otherworld-Entwined`（或从 U 盘拷文件夹），
   同样放任意位置。
3. **SDK 路径不用手工配**：双击项目根的 `启动游戏.bat`，它按下面顺序自己找：
   1. 环境变量 `RENPY_SDK`（指 SDK 目录）或 `RENPY`（指 `renpy.exe` 全路径）；
   2. 同目录的 `sdk_path.txt`（上一次自动记住的路径）；
   3. 自动扫描 `%USERPROFILE%`、下载/桌面/文档、各盘根目录、`\Game`、`\Tools`、`%LOCALAPPDATA%\Programs`
      下的 `renpy*-sdk` 文件夹；
   4. 都没有 → 提示你粘贴一次路径，回车后自动写进 `sdk_path.txt`，下次不再问。

   `sdk_path.txt` 已加入 `.gitignore`，是本机配置，不会提交、不会带到别的机器。
   想先确认它找到了哪个 SDK，可以运行 `启动游戏.bat --check`（只打印路径，不启动游戏）。
4. **字体不用管**：`game/fonts/SourceHanSansLite.ttf` 在仓库里。
5. **想带存档**：把旧机的 `%APPDATA%\RenPy\OtherworldEntwined-1\` 拷到新机同一位置
   （Linux/macOS 是 `~/.renpy/OtherworldEntwined-1/`）。
   （`config.save_directory` 必须保持 `"OtherworldEntwined-1"`，改了就读不到。）

### 12.3 三条自检命令

```bash
"<SDK>/renpy.exe" "<项目>" lint    # 期望：0 错误，输出 13 menus / 19 images / 33 screens
"<SDK>/renpy.exe" "<项目>" test    # 期望：Status: PASSED（12 个用例，约 70 秒）
双击 启动游戏.bat                   # 期望：进主菜单 → 开始游戏 → 开场旁白 → 家里
```

三条都过，环境就算迁移完成。任何一条失败，先看项目根的 `log.txt` / `traceback.txt`。

### 12.4 注意

- **Ren'Py 启动器的项目列表是「每台机器本地」的**（Windows 存 `%APPDATA%\RenPy\launcher-4\`），
  换机后列表是空的或残留旧路径，需要重新「添加项目」——直接指向项目根即可。
- 用 `.bat` 启动最省事，完全绕开启动器，也不依赖启动器里记的路径。
- 如果新机 SDK 版本更高，首次运行会重新编译 `.rpyc`，属正常现象。

---

## 13. 术语表

| 词 | 含义 |
|---|---|
| `nb_` | Normal Battle，普通战斗系统的统一前缀 |
| `hb_` | H Battle，战斗H系统的统一前缀 |
| 占位回退 | 图片文件不存在时自动用带标注的色块代替 |
| 导航循环 | `village_loop`：界面 ↔ 事件分发的死循环 |
| 收服 | 把特殊 NPC 加入 `recruited_npcs`，战斗中可助战 |
| 双面板 | 主角同时拥有普通战斗面板与 H 战斗面板两套属性 |
