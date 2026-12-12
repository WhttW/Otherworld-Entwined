# Otherworld-Entwined

# Ren'Py 8 异世界冒险 RPG 框架设计文档

## 1. 项目概述与技术规范
* **引擎版本**：Ren'Py 8.x（Python 3 环境）
* **目标分辨率**：1920 × 1080
* **核心玩法**：轻度回合制 RPG + 特殊 NPC「战斗H」收服系统。
* **开发策略**：**分阶段模块化开发**。第一阶段先跑通「双面板数据结构 + 普通战斗 + 测试收服流程」，为第二阶段接入「5秒 WebM 视频循环的战斗H」预留完整接口，确保后期扩展不破坏存档与现有逻辑。

---

## 2. 目录结构规范（严格遵守）
所有脚本放在 `game/scripts/` 目录下，按数字前缀控制加载顺序，禁止把所有代码堆在 `script.rpy` 中：

```text
game/
├── gui/                  # Ren'Py 官方 GUI 自动生成的界面素材（勿手改）
├── fonts/                # 中文字体（思源黑体 Lite + 行囊标题的思源宋体 Bold）
├── images/               # 静态图（bg/, char/, cg/, ui/）
├── movies/               # 5秒循环短视频（统一 .webm VP9 格式）
├── audio/                # bgm/, sfx/, voice/
├── gui.rpy               # GUI 尺寸/配色/字体（1920×1080，1.5 倍基准）
├── screens.rpy           # Ren'Py 标准界面（对话框、主菜单、存档等）
├── guisupport.rpy        # GUI 素材生成与缩放（scale = 1.5，对应 1080p）
├── testcases.rpy         # 自动化冒烟测试，仅开发期使用
├── dev_selftest.rpy      # 战斗逻辑自检（21 项，写报告到 docs/dev_selftest.txt）
├── dev_flows.rpy         # UI 流程测试（商店/战斗/回合/升级/边界分支）
└── scripts/
    ├── 00_stats.rpy         # 数值总入口：等级 / 面板 / 装备加成 / 道具数值与售价（唯一取数处）
    ├── 00_skills.rpy        # 技能主数据（data/skills.json）：普通/S技/助战/特殊战斗招式
    ├── 00_vfx.rpy           # 技能特效（data/vfx.json）：取图 / 尺寸 / 时长 / 关键帧插值 / 落点 / 自检
    ├── 01_assets.rpy        # 占位图/真实图片与视频路径注册 + 立绘标准自检
    ├── 02_player_data.rpy   # 核心数据层：主角双面板属性、NPC数据结构、队伍与背包
    ├── 03_normal_battle.rpy # 普通战斗系统（逻辑 + UI，统一使用 nb_ 前缀）
    ├── 04_h_battle.rpy      # 特殊战斗：回合数值 + 剧本入口（统一 hb_ 前缀）
    ├── 05_story.rpy         # 游戏入口与开场剧情，只负责「从哪里开始讲」
    ├── 06_village.rpy       # 村庄场景：地点数据表、场景导航界面、导航主循环
    ├── 07_ui_cn.rpy         # 界面中文化（translate None strings）
    ├── 08_village_events.rpy # 村庄事件：状态页、背包、杂货铺、艾琳收服、出村战斗
    ├── 09_ui_style.rpy      # 奇幻木质暗金 UI 样式总库（面板/按钮/血条/任务行）
    ├── 10_quests.rpy        # 任务系统：QUEST_DB 数据表 + 进度引擎 + 任务日志界面
    ├── 11_npcs.rpy          # 村庄 NPC：立绘/摆位/对话/铁匠强化 + 头顶任务标记
    ├── 12_sp_battle_screen.rpy # 特殊战斗界面（中央动画 / 两条槽 / 操作面板）
    ├── 13_roster.rpy        # 名录数据层：配装状态、装备实例仓库、名录状态、等级/面板唯一来源
    ├── 14_roster_screen.rpy # 冒险者名录界面（总览 / 详情 / 换装）
    ├── 15_bag.rpy           # 行囊数据层：道具图鉴、条目摊平、使用/赠予/穿戴
    └── 16_bag_screen.rpy    # 行囊界面（照 code_artifact (2).html 的扁平双栏样式）
```

> 数据文件放 `game/data/`：`skills.json`（**全部技能**）、`vfx.json`（**技能特效**）、
> `equipment.json`（装备）、`monsters.json`（怪物 + 掉落）、`items.json`（普通道具）、
> `asset_manifest.json`（立绘体检结果）。
> **解耦规矩**：技能 / 特效 / 装备 / 道具都只能引用 JSON 里的 id，角色表里不许内联定义；
> 技能数值改 JSON 一处，所有引用它的角色一起变（启动自检会在日志里报违规）。
> 技能特效同理：技能只写 `vfx` / `cutin` 的 id，**特效图、尺寸、时长、动画、落点全在 `vfx.json`**，
> 换特效不碰技能、换技能不碰图。
> 角色数据跟着角色目录走：`game/characters/<id>/character.rpy`（+ `dialogue.rpy` / `images/` / `videos/`），
> 立绘按 `char_<id>` / `_smile` / `_angry` 命名会在 `init 10` 自动注册，**不用改 `01_assets.rpy`**。
> 加新角色：`python tools/import_character.py "<角色文件夹>" [--install]`，字段与素材规格见 `docs/CHARACTER_SPEC.md`。
> 立绘只有一套标准（1080×1440 透明，头顶 y=127 / 脚底 y=1394）：`python tools/asset_frame.py --fix --avatar`
> 把素材归一化并重裁头像；**不给单个角色调 zoom / 站位**。同伴等级跟主角同级（`roster_level()`），
> 角色表里不许再写 `roster.level` / `roster.base_stats`。
> UI 素材由脚本生成时，脚本放根目录 `tools/`（如 `tools/gen_bag_ui.py` → `game/images/ui/bag/`）。
> 阶段说明：05 已拆分出 06/08（场景与事件）与 07（界面文案），避免单文件超过 200 行；
> 后续新增区域（森林、镇子）同样单独建文件，不要塞回 05。
> 任务的**数据**统一放 `QUEST_DB`（`10_quests.rpy`），加任务只加一条数据，不要写新的判定分支。

---

## 3. 核心数据结构（`02_player_data.rpy`）
为防止后期更新导致旧存档报错，**第一阶段必须提前定义好所有普通属性与 H 属性字段**。

### 3.1 主角类（`Player`）
* **基础与资源**：`name`, `level`, `exp`, `max_exp`, `gold`
* **普通战斗面板（Normal Panel）**：
  * `hp`, `max_hp`（生命值）
  * `mp`, `max_mp`（技能点/蓝量）
  * `atk`（攻击力）、`def_`（防御力）
* **H 战斗面板（H Panel - 预留占位）**：
  * `stamina`, `max_stamina`（体力/理性，决定挣脱成功率）
  * `pleasure`, `max_pleasure`（快感值，0~100，满则败北）
  * `technique`（技巧）、`endurance`（忍耐）
* **方法**：`gain_exp(amount)`（含升级公式 `max_exp = int(100 * (level ** 1.5))` 及升级属性成长）。

### 3.2 特殊 NPC 类（`SpecialNPC`）
* **基础信息**：`id`, `name`, `affection`（好感度）, `is_recruited`（布尔值，是否已入队）
* **助战属性（入队后用于普通战斗）**：`assist_skill_name`, `assist_power`（助战技能威力或回血量）
* **H 战斗属性（预留）**：`h_pleasure`, `h_max_pleasure`, `h_videos`（字典，存放不同体位对应的 `.webm` 路径）

### 3.3 全局状态变量（使用 `default` 定义）
* `default player = Player()`
* `default npc_db = {...}`（存放所有可攻略 NPC 对象）
* `default recruited_npcs = initial_party_ids()`（已入队的 NPC ID 列表，普通战斗直接读取此列表；开局名单由角色表 `roster.starting` 决定）
* `default inventory = {...}`（道具 id → 数量）、`default item_info = build_item_info()`（由 `data/items.json` 生成）
* `default roster_equip = {}`（`cid → {槽位: 装备实例 uid}`）、`default equipment_bag = []`（装备实例仓库）
* `default bag_query = ""`（行囊搜索框）、`default bag_msg = ""`（行囊操作提示条）

---

## 4. 模块功能设计

### 4.1 普通战斗系统（`03_normal_battle.rpy` - 第一阶段核心）
* **命名规范**：所有类、变量、Screen、Label 必须以 `nb_` 开头（如 `nb_battle_screen`、`nb_start_battle`）。
* **核心机制**：
  * **只有同伴上场**：主角不参战，出战单位是 `recruited_npcs` 里的同伴（最多 4 人，按顺序逐个行动，全队行动完敌人反击一次）。
  * 指令：**普攻**、**技能（点开后向右展开技能表，显示 MP 消耗）**、**S技（攒满 100 CP 的奥义）**、**道具**、**逃跑**。
  * 同伴的出战立绘、1 级基准面板、MP 技与 S 技全部写在角色表 `normal_battle` 里，战斗脚本不按角色名写死。
  * 界面按参考图：敌人只有头顶姓名小匾（名字 + 红条）；四名同伴的大立绘并排站满底部，各自身前一条姓名小匾 + HP / MP 细条。
  * 不做自动战斗：每回合需要玩家点同伴立绘后手动选择指令。
  * 伤害基础公式：`max(1, 攻击者atk * 技能倍率 - 防御者def_)`。
  * **固定站位（`NB_FORMATIONS`）**：敌人只数 1/2/3 时各有一套固定阵型（`cx` 中心 x / `ypos` 脚下 y / `w`·`h` 显示尺寸 / `plate_y` 名牌 y），
    由「近到远、由大到小」排列，第三只最靠右上。**站位只在阵型表里改一处**，界面和特效都跟着走，不按画面硬调坐标。
  * **攻击目标选择**：点敌人立绘或头顶名牌都能切换目标，面板左上显示「攻击目标：XXX」，选中敌人牌匾上方有 `▼ 目标` 浮动角标；
    单体技打选中的那只，`target: "all"` 的技能打全场。
  * **技能特效（`data/vfx.json`）**：技能只写 `vfx`（命中特效）/ `cutin`（奥义横幅）的 id；特效的图、尺寸、时长、关键帧动画、落点都在 JSON。
    落点由 `nb_foe_pos()` / `nb_group_pos()` 从阵型表推导（单体=目标身上，全体=敌人区域中心），特效跟着站位走。
    伤害/治疗**即时结算**，特效播放时长当 `timer` 延迟，放完才进入敌人反击（不会「技能和还手同时跳出来」）。
  * **注意（Ren'Py 坑）**：位置属性里 `float` 一律按「屏幕比例」解释，像素坐标必须给 `int` —— `vfx_pos()` 因此返回整数。
  * 战后结算：增加 `exp` 与 `gold`，触发升级提示，返回主流程；逃跑不结算，全员倒下则扣金币撤回村口。

### 4.2 特殊战斗（`04_h_battle.rpy` + `12_sp_battle_screen.rpy`）
* **命名规范**：统一以 `hb_` 开头（如 `hb_start_battle(npc_id)`）。
* **两条槽**：同伴「满足度」`npc.h_pleasure` 填满 100 = 你赢（收服）；主角「射精值」`player.pleasure` 填满 100 = 你输。
* **回合**：她先出一招（`HB_SKILLS` 随机抽一支，webm 在画面正中直接播放、不套边框），
  两条槽按 `5+回合` / `3+回合//3` 上涨，越拖越狠；然后从「挣脱束缚 / 忍耐防卫 / 反客为主」里选一个回应——
  攒满 3 点主动权再反客为主，才是赢法。
* **你出手不写旁白**：她的立绘头顶弹对话框（`images/ui/bubble.png`），用她自己的台词回应（`HB_ACTIONS[].react`，每条随机取一句）。
* **界面**：中央动画按原生比例居中（`hb_webm_size()` 直接读 webm 头拿分辨率，只缩不放）；
  右上满足度、右侧她的对话框、底部射精值、左侧操作面板 + 竖排「操作」标签。
* **加人**：`HB_SKILLS` 里加一条 + `game/movies/sp/` 放文件，界面不用改。

### 4.3 任务系统与村庄 NPC（`10_quests.rpy` / `11_npcs.rpy`）
* **任务即数据**：`QUEST_DB` 每条任务 = 标题 / 委托人 / 描述 / 目标列表 / 奖励 / 前后置关系。
  目标只有四种 `kind`：`kill`（击败指定敌人）、`item`（持有素材）、`level`（等级）、`battle`（胜场）。
* **进度不落存档**：只存 `quest_states[qid] = active / done`，「可交付」每次由背包与击杀计数实时算出来。
* **战斗接线**：胜利结算依次做「发经验 → 掷素材掉落 → `quest_record_victory()` 累计击杀」，
  再把任务进度写进战后旁白（`【任务名】史莱姆凝胶 1/3`）。
* **界面**：顶部任务图标 / 广场左上「追踪」浮窗 / `quest_log_screen`（左列表 + 右详情，可接取·交付·追踪）。
* **NPC**：村长 奥兰（主线 3 环）、诺拉（委托板支线）、薇拉（采药）、铁匠 格伦（金币 + 狼牙强化武器）、
  店主 巴尔特（买卖）。头顶按状态挂 `!`（可接）/ `?`（进行中·可交付）/ 红心（可收服）标记。
* **素材压缩**：NPC 立绘 1752×2336 / 7 MB → 1080×1440 / 1 MB；任务图标 2048×2048 / 9 MB → 160×160 / 40 KB。

---

## 5. AI 协作与代码规范
1. **前期全面使用占位符**：第一阶段不要引用不存在的图片或视频文件，背景和角色立绘统一用 Ren'Py 的 `Solid("#色值")` 色块 + 文字标签代替，确保零素材也能直接运行。
2. **变量名锁定**：后续修改代码时，严禁擅自重命名 `02_player_data.rpy` 中已定义的属性名。
3. **代码简洁可读**：每个 `.rpy` 文件尽量控制在 200 行以内，关键逻辑附带简短中文注释。

---

## 6. 第一阶段开发任务（请 AI 直接执行）
请严格按照上述文档，为我生成第一阶段**可直接运行**的完整最小原型（MVP），包含以下 5 个文件：
1. `01_assets.rpy`（定义主角、测试杂兵、1名测试特殊NPC及色块占位图）
2. `02_player_data.rpy`（完整的双面板数据结构、升级逻辑、NPC数据）
3. `03_normal_battle.rpy`（普通回合制战斗：同伴出战 + 逐人手动指令）
4. `04_h_battle.rpy`（测试收服接口，胜利后将特殊NPC加入助战列表）
5. `05_story.rpy`（主测试循环菜单：查看双面板状态 / 进入普通战斗打怪升级 / 挑战特殊NPC触发收服）

---

## 7. 当前实现进度（2026-12-12）

第一阶段 MVP 已跑通，具体落地情况：

| 模块 | 状态 | 说明 |
|---|---|---|
| 双面板数据结构 | 完成 | `Player` / `SpecialNPC` 全部字段预留，`gain_exp` 使用 `100 * level ** 1.5` 曲线 |
| 普通战斗 | 完成 | 同伴出战（主角不上场，最多 4 人）/ 普攻 / 技能表 / S技 / 道具 / 逃跑，伤害公式 `max(1, atk*倍率 - def)` |
| 特殊战斗 | 完成 | `hb_start_battle(npc_id)`：满足度 / 射精值对抗，招式动画居中播放（艾琳 5 招 / 雪之下 3 招 8 支 webm）；战斗背景与立绘站位都由角色表 `h_battle.battle_bg / seat` 给；艾琳是初始角色（`roster.starting`），特殊战斗是入队后的奖励关，胜负不改变队伍 |
| 同伴入队条件 | 完成 | 入队门槛用 `item` 类任务实现：雪之下雪乃要 5 瓶治疗药水（`q_join_yukino`），够数后 `quest_turn_in` 扣素材 → `roster_join` 入队，任务日志与头顶标记自动带上；初始角色走 `roster.starting` |
| 冒险者名录 | 完成 | 三列卡片网格 → 角色详情 / 换装；**只列已入队的同伴**（未入队不占位），仓库列出全部拥有的装备实例（含正穿着的与初始配装，标「已穿戴」/「自带」），卸下不会消失；等级与战斗面板同一来源（`roster_level()` / `normal_battle`） |
| 村庄场景 | 完成 | 家 / 广场 / 杂货铺 / 村口 四个地点，数据驱动导航，见 `06_village.rpy` |
| 开场剧情 | 完成 | 醒来自白 → 出门，无引路人角色 |
| 中文化 | 完成 | 界面文字已中文化，字体为思源黑体 Lite |
| 任务系统 | 完成 | 主线 3 环 + 支线 4 条（含雪之下的入队任务「雪之下的条件」），任务日志 / 追踪浮窗 / 头顶 `!` `?` 标记，进度实时算 |
| 村庄 NPC | 完成 | 5 名固定 NPC（村长 / 店主 / 铁匠 / 薇拉 / 诺拉）+ 可入队同伴；一地点可站多人，≥3 人时 `village_layout()` 自动均分并缩到 0.46，不会互相压住 |
| 素材掉落 | 完成 | 史莱姆凝胶 / 狼牙 / 林间草药，接任务与铁匠强化 |
| 装备系统 | 完成 | 装备主数据在 `game/data/equipment.json`；16 件装备 × N/R/SR/SSR 品级（纯倍率，槽位/属性/权重/品级规则写死在 `00_equipment.rpy`）；装备加成直接进同伴战斗面板 |
| 数值统一取数 | 完成 | `scripts/00_stats.rpy` 是全项目唯一的取数入口：`ally_level()`（跟主角同级）、`ally_base()` / `ally_panel()` / `ally_total()`（normal_battle 基准 + `ALLY_GROWTH` 成长 + 装备加成）、`equip_bonus()`、`item_value()` / `item_price()` / `item_effect_text()`（items.json）；名录、状态页、战斗、商店全部调同一批函数，`stat_audit()` 启动自检同一数值写两处的情况 |
| 技能数据解耦 | 完成 | 普通 MP 技 / S技 / 助战 / 特殊战斗招式全部登记在 `game/data/skills.json`，角色表只写 id，特殊战斗额外挂自己的 `videos` 与 `cast_lines`；`skill_audit()` 启动自检，引用不存在的 id 或内联定义都会报出来 |
| 技能特效 | 完成 | `game/data/vfx.json` 是特效唯一来源（图 / 尺寸 / 时长 / 关键帧 `keys` / 落点），`00_vfx.rpy` 负责加载与关键帧插值；技能只写 `vfx` / `cutin` id。雪乃「冷语破防」「静雪连斩」+ S技「绝对零度·断罪」（冰莲 + 16:9 奥义特写），艾琳 S技可上特写。特效落点由 `NB_FORMATIONS` 阵型表推导，单体打目标身上、全体落敌人区中心；`vfx_audit()` 启动自检。素材用 `tools/import_vfx.py` 去毛边 + 预乘 alpha 缩放，源图在 `D:/DownLoad/雪之下雪乃/技能特效/` |
| 敌人阵型 | 完成 | `NB_FORMATIONS`：1 / 2 / 3 只敌人各一套固定站位（近大远小），击杀后其余敌人不重新排位；点立绘 / 名牌都能切目标 |
| 立绘统一标准 | 完成 | `CHAR_ART`：立绘 1080×1440（头顶 y=127 / 脚底 y=1394）、出战 960×1400（同比例）、头像 256×256（固定窗口从立绘裁）；特殊战斗站位 `HB_CHAR_SEAT` 全局一套，不按角色调；`tools/asset_frame.py` 体检 + 归一化（原图备份 `images/_original/`） |
| 角色快速接入 | 完成 | `tools/import_character.py "<文件夹>"`：读外部 `角色配置.json` + `image/` + `video/`，自动缩图/裁头像、映射普通战斗与特殊战斗数值、生成 `character.rpy` 与剧本草案，并打印「缺什么」清单；立绘自动注册（`char_auto_images()`），新增角色无需改公共文件。规格见 `docs/CHARACTER_SPEC.md` |
| 装备来源校验 | 完成 | `equip_exists()` 统一把关：装备实例只能由 `data/equipment.json` 里的 item 生成，角色默认配装 / 怪物掉落池 / 老存档引用不存在的 id 都不会凭空造出装备；`equip_audit()` 启动自检 |
| 行囊（背包） | 完成 | 双栏扁平界面（照 `code_artifact (2).html` 的样式）：分类页 / 搜索 / 排序 + 右侧检视；道具主数据在 `game/data/items.json`，装备实物来自 `equipment_bag`；支持使用 / 赠予 / 穿戴 / 卸下，操作提示条 2.5 秒自动消失 |
| 怪物图鉴 | 完成 | 数据在 `game/data/monsters.json`；数值/立绘/区域 + 素材与装备掉落（掉落物 id 跟着怪物走）；战斗表与掉落表启动时由 JSON 生成 |
| 自动化测试 | 完成 | `test` 跑主链路；`test dev_selftest` 跑 21 项逻辑自检；`test flow_xxx` 跑各分支流程（含 `flow_quest` / `flow_npc`） |

待办：森林外围扩展成独立区域（目前从村口直接触发战斗）、BGM/音效、真实立绘与背景、
更多特殊 NPC 的招式动画（结构已支持，只缺素材）。

---

## 8. 如何运行

**最省事：双击项目根目录下的 `启动游戏.bat`。** 它会在本机自动找到 Ren'Py SDK，然后直接进游戏，
不需要你改任何路径（换电脑、换盘、换 SDK 解压位置都不用改）。

它最终执行的命令就是这一条（`` `<SDK>` `` 换成你机器上的 SDK 目录，`` `<项目>` `` 就是本文件夹）：

```bat
"<SDK>\renpy.exe" "<项目>"
```

关键点：`renpy.exe` 后面**必须带项目目录**。
- 带目录 → 该目录被当作 basedir，直接运行 `game/` 里的游戏；
- 不带目录（直接在 SDK 里双击 `renpy.exe`）→ 打开的是 **Ren'Py 启动器**，不是游戏。
  启动器里若旧项目记录已失效或指向别的目录，就会出现「打开的项目不对」。

`启动游戏.bat` 的查找顺序（前一步命中就不往下走）：

1. 环境变量 `RENPY_SDK`（SDK 目录）或 `RENPY`（`renpy.exe` 全路径）；
2. 项目根同目录的 `sdk_path.txt`（上次自动记住的路径，本机配置，不进 git）；
3. 自动扫描 `%USERPROFILE%`、下载/桌面/文档、各盘根目录、`\Game`、`\Tools` 等位置的 `renpy*-sdk`；
4. 都没找到 → 提示粘贴一次路径，回车后写入 `sdk_path.txt`。

想确认它找到了哪个 SDK：命令行运行 `启动游戏.bat --check`（只打印路径，不启动游戏）。

判定标准：**被打开的文件夹里能直接看到 `game` 子目录，且 `game` 里有 `options.rpy` 和 `scripts/`。**

> 常见坑 1：不要在项目目录里再「新建 Ren'Py 项目」。嵌套出来的内层目录是官方空白模板
> （`game/script.rpy` 只有两句话，结尾 `return`），玩起来就是「对话两句 → 回到标题界面」。
>
> 常见坑 2：启动器项目列表里的旧记录（指向已删除目录）需要手动移除，否则启动器会报找不到项目。

---

## 9. 素材规格

完整清单见 **`docs/素材清单.md`**（尺寸、格式、命名、优先级、ffmpeg 转码命令）。

要点速记：

| 类别 | 尺寸 | 命名与路径 |
|---|---|---|
| 场景背景 | 1920×1080，PNG-24 | `game/images/bg/bg_home.png` 等，共 6 张 |
| 角色立绘 | 1080×1440，PNG-32 透明 | `game/images/char/char_elin_normal.png` 等 |
| 剧情 CG | 1920×1080 | `game/images/cg/` |
| 战斗H循环视频 | 1920×1080，5 s，VP9 webm，无音轨 | `game/movies/hb_elin_front.webm` |
| 技能特效 | 2048×2048 透明 PNG（奥义特写 16:9 JPEG） | 源图丢到任意素材目录，跑 `python tools/import_vfx.py "<目录>"` → 归一到 `game/images/vfx/`（1024² / 1600×900），再在 `data/vfx.json` 加一条 |
| 行囊 UI 素材 | 九宫格 PNG，1px 金色描边 | `game/images/ui/bag/`，由 `tools/gen_bag_ui.py` 生成（改样式改脚本重跑） |
| BGM / 音效 | ogg，BGM 60~120 s 可循环 | `game/audio/bgm/`、`game/audio/sfx/` |

**缺图回退机制**：`01_assets.rpy` 里所有图像都经 `art_img()` / `art_sprite()` 加载，
文件不存在自动退回色块占位。所以素材可以一张一张丢进去，丢一张生效一张，不会因为缺文件报错。

---

## 10. 文档索引

| 文档 | 内容 | 什么时候看 |
|---|---|---|
| `README.md`（本文） | 原始需求、规范、进度、运行方式 | 第一次接触项目 |
| `docs/SDD.md` | 软件设计文档：分层结构、数据结构、系统设计、踩坑清单、技术债、**换电脑续作指南** | 改代码前 / 换机器时 |
| `docs/素材清单.md` | 美术与音频交付规格：尺寸、格式、命名、优先级、ffmpeg 命令 | 找素材时 |

> **换电脑前必读 `docs/SDD.md` 第 0 章与第 12 章**：当前 `game/` 目录尚未纳入 git 提交，
> 直接 clone 到新机器会拿不到代码，必须先 `git add -A && git commit && git push`。
