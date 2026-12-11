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
│   ├── images/{bg,char,cg,ui}    # 美术素材落位处（当前只有 .gitkeep）
│   ├── movies/               # 战斗H 的 5 秒 webm 循环
│   ├── audio/{bgm,sfx,voice} # 音频
│   └── scripts/
│       ├── 01_assets.rpy     # 资源层：图像定义 + 缺图回退
│       ├── 02_player_data.rpy# 数据层：Player / SpecialNPC / 全局状态
│       ├── 03_normal_battle.rpy  # 普通战斗（逻辑 + UI）
│       ├── 04_h_battle.rpy   # 收服接口（H 系统第一阶段空壳）
│       ├── 05_story.rpy      # 游戏入口 + 开场剧情
│       ├── 06_village.rpy    # 场景数据表 + 导航界面 + 导航主循环
│       ├── 07_ui_cn.rpy      # 界面中文化
│       └── 08_village_events.rpy # 状态页 / 杂货铺 / 艾琳 / 出村战斗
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
| 收服层 | `04_h_battle`       | `hb_start_battle(npc_id)`：收服 / 撤退 | 02          |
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
| `npc_db`         | `dict[str, SpecialNPC]` | 当前只有 `"elin"`               |
| `recruited_npcs` | `list[str]`             | 已收服 id，战斗「同伴助战」读它           |
| `inventory`      | `dict[str, int]`        | 目前只有 `"potion"`             |
| `item_info`      | `dict[str, (名, 描述)]`    | 道具文案                        |
| `village_loc`    | `str`                   | 当前地点 id                     |
| `village_flags`  | `dict[str, bool]`       | `elin_met` / `shop_visited` |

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

状态机：`nb_phase ∈ {player, victory, defeat}`（另有 `idle` 初值）。

```
nb_start_battle:
    nb_prepare("forest")        ← 生成敌人，phase=player
    while nb_phase == "player":
        call screen nb_battle_screen
        nb_player_action(_return)     ← 执行玩家行动 + 敌方反击
    if phase == victory: call nb_settle_victory
    else:                call nb_settle_defeat
    return
```

**为什么用 `while` + `call screen`，而不是在函数里 `renpy.jump`**：  
`init python` 里的函数用 `renpy.jump` 跳出会打乱 call 栈（曾导致「打完战斗掉回主菜单」）。  
现在的写法里，函数只改状态，由 label 层决定流程。

其它要点：

| 机制          | 实现                                                                              |
| ----------- | ------------------------------------------------------------------------------- |
| 自动战斗        | 界面里 `timer 0.6 repeat True action Return("auto")`；`auto` 会按敌人血量在普攻/重击间选         |
| 敌人成长        | `nb_make_enemy`：按 `player.level - base.lv` 提升 HP/EXP/金币（×1.18/级）与 ATK/DEF       |
| 敌人图鉴        | `NB_ENEMY_TABLE["forest"]`：腐化史莱姆(Lv1) / 荒野狼(Lv3)                                |
| 助战          | 读 `recruited_npcs[0]`，伤害 `atk*0.3 + assist_power`（×0.9），同时回 `assist_power*2` HP |
| 掉落          | 40% 概率掉 1 瓶药水                                                                   |
| MP 不足 / 无药水 | 直接 return，**不消耗回合**，只改 `nb_log` 提示                                              |

> **技术债**：`nb_start_battle` 里区域写死 `"forest"`，`nb_prepare` 默认参数也是 `"forest"`。  
> 将来做多区域时改成 `nb_start_battle(area="forest")` 并让 `08` 传参。

### 6.3 收服接口（`04_h_battle.rpy`）

第一阶段是**空壳**：`label hb_start_battle(npc_id)` 只弹一个两选一菜单。

- 「迎上去」→ `npc.recruit()` + 加入 `recruited_npcs` → 好感 30；
- 「后退一步」→ 什么都不改。

第二阶段的规划写在文件头注释里：循环播放 `movies/*.webm` 作为体位状态机、  
区分「我方主动 / 敌方女上位拘束」、快感条与体力条、倍速、右键隐藏 UI。  
数据位（`player.stamina/pleasure`、`npc.h_pleasure/h_videos`）已经预留好，不用改结构。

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

尺寸/命名/优先级全部在 **`docs/素材清单.md`**，摘要：

| 类别        | 规格                          | 数量                                         |
| --------- | --------------------------- | ------------------------------------------ |
| 场景背景      | 1920×1080，PNG-24            | 6（A 家 / B 广场 / C 杂货铺 / D 村口 / E 森林 / F 战斗） |
| 角色立绘      | 1080×1440，PNG-32 透明         | 6 文件（主角 1、艾琳 3 表情、小怪 2）                    |
| 战斗H视频     | 1920×1080，5.0s，VP9 webm，无音轨 | 先 1 个                                      |
| BGM / SFX | ogg                         | 3 / 6                                      |

---

## 8. 测试与验证

`game/testcases.rpy` 里只有一个用例 `default`，跑完整链路（约 15 秒）：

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
"<SDK>/renpy.exe" "<项目>" lint    # 期望：0 错误，输出 2 menus / 13 images / 28 screens
"<SDK>/renpy.exe" "<项目>" test    # 期望：Status: PASSED（约 15 秒）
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
