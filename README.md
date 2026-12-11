# Otherworld-Entwined

# Ren'Py 8 成人向双系统 RPG 框架设计文档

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
├── images/               # 静态图（bg/, char/, cg/, ui/）
├── movies/               # 5秒循环短视频（统一 .webm VP9 格式）
├── audio/                # bgm/, sfx/, voice/
└── scripts/
    ├── 01_assets.rpy        # 角色定义、占位图/真实图片与视频路径注册
    ├── 02_player_data.rpy   # 核心数据层：主角双面板属性、NPC数据结构、队伍与背包
    ├── 03_normal_battle.rpy # 普通战斗系统（逻辑 + UI，统一使用 nb_ 前缀）
    ├── 04_h_battle.rpy      # 战斗H系统（逻辑 + UI，统一使用 hb_ 前缀，第一阶段仅留空壳接口）
    └── 05_story.rpy         # 游戏入口、主界面菜单、剧情与战斗触发测试流
```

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
* **基础信息**：`id`, `name`, `affection`（好感度）, `is_recruited`（布尔值，是否已收服）
* **助战属性（收服后用于普通战斗）**：`assist_skill_name`, `assist_power`（助战技能威力或回血量）
* **H 战斗属性（预留）**：`h_pleasure`, `h_max_pleasure`, `h_videos`（字典，存放不同体位对应的 `.webm` 路径）

### 3.3 全局状态变量（使用 `default` 定义）
* `default player = Player()`
* `default npc_db = {...}`（存放所有可攻略 NPC 对象）
* `default recruited_npcs = []`（存放已收服的 NPC ID 列表，普通战斗直接读取此列表）

---

## 4. 模块功能设计

### 4.1 普通战斗系统（`03_normal_battle.rpy` - 第一阶段核心）
* **命名规范**：所有类、变量、Screen、Label 必须以 `nb_` 开头（如 `nb_battle_screen`、`nb_start_battle`）。
* **核心机制**：
  * 轻量化回合制，主角可选：**普通攻击**、**重击技能（耗 MP）**、**NPC 助战（读取 `recruited_npcs`，若为空则置灰）**、**防御/回血**。
  * 提供一个**「自动战斗」**开关按钮，开启后自动执行普攻/技能。
  * 伤害基础公式：`max(1, 攻击者atk * 技能倍率 - 防御者def_)`。
  * 战后结算：增加 `exp` 与 `gold`，触发升级提示，返回主流程。

### 4.2 战斗H系统（`04_h_battle.rpy` - 第二阶段预留接口）
* **命名规范**：统一以 `hb_` 开头（如 `hb_start_battle(npc_id)`）。
* **第一阶段实现**：只需写一个极简测试 Label `hb_start_battle(npc_id)`，弹出菜单选项「模拟战斗H胜利（收服NPC）」和「撤退」，选中胜利后将 `npc_id` 加入 `recruited_npcs` 并返回。
* **第二阶段目标（供后续参考）**：循环播放 5 秒 `.webm` 视频作为体位状态机，区分我方主动体位与敌方女上位拘束状态，支持快感条、体力条、倍速播放与右键隐藏 UI。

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
3. `03_normal_battle.rpy`（完整的普通回合制战斗逻辑 + 极简可用 UI + 自动战斗 + 队友助战）
4. `04_h_battle.rpy`（测试收服接口，胜利后将特殊NPC加入助战列表）
5. `05_story.rpy`（主测试循环菜单：查看双面板状态 / 进入普通战斗打怪升级 / 挑战特殊NPC触发收服）
