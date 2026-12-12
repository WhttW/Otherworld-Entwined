# 02_player_data.rpy —— 核心数据层：主角双面板、特殊 NPC、队伍与背包
# 注意：本文件已定义的属性名被其它模块引用，后续严禁重命名（见 README 第 5 节）。

init python:

    class Player:
        """主角：普通战斗面板（Normal Panel）+ H 战斗面板（H Panel，预留）"""

        def __init__(self):
            # 基础与资源
            self.name = "主角"
            self.level = 1
            self.exp = 0
            self.max_exp = 100
            self.gold = 0

            # 普通战斗面板
            self.hp = 160
            self.max_hp = 160
            self.mp = 60
            self.max_mp = 60
            self.atk = 24
            self.def_ = 10

            # H 战斗面板（第一阶段只展示，不参与战斗判定）
            self.stamina = 100
            self.max_stamina = 100
            self.pleasure = 0
            self.max_pleasure = 100
            self.technique = 10
            self.endurance = 10

        def gain_exp(self, amount):
            """获得经验，返回是否升级"""
            self.exp += amount
            leveled = False
            while self.exp >= self.max_exp:
                self.exp -= self.max_exp
                self.level += 1
                # 升级曲线（README 锁定）
                self.max_exp = int(100 * (self.level ** 1.5))
                # 属性成长
                self.max_hp += 15
                self.max_mp += 8
                self.atk += 4
                self.def_ += 2
                self.max_stamina += 5
                self.max_pleasure += 5      # 精力成长 = 特殊战斗里能扛得更久
                # 升级回满
                self.hp = self.max_hp
                self.mp = self.max_mp
                leveled = True
            return leveled

        def full_restore(self):
            """休息：普通面板与体力回满，快感清零"""
            self.hp = self.max_hp
            self.mp = self.max_mp
            self.stamina = self.max_stamina
            self.pleasure = 0

    class SpecialNPC:
        """可收服的特殊 NPC：助战属性 + H 战斗属性（预留）"""

        def __init__(self, npc_id, name, assist_skill_name, assist_power,
                     h_max_pleasure=100):
            self.id = npc_id
            self.name = name
            self.affection = 0
            self.is_recruited = False

            # 助战（普通战斗）
            self.assist_skill_name = assist_skill_name
            self.assist_power = assist_power

            # H 战斗（第二阶段）
            self.h_pleasure = 0
            self.h_max_pleasure = h_max_pleasure
            self.h_videos = {}      # {"体位名": "movies/xxx.webm"}

        def recruit(self):
            self.is_recruited = True
            if self.affection < 100:
                self.affection = min(100, self.affection + 30)


init python:

    def initial_party_ids():
        """开局就在队里的同伴：角色表 roster.starting=True。
        入队靠对话（roster_join），特殊战斗只作为入队后的奖励关，不再是收服条件。"""
        return [c["id"] for c in chars_with_role("companion")
                if (c.get("roster") or {}).get("starting")]

    def build_npc_db():
        """可收服同伴的运行时对象：名字、助战技能、满足度上限都来自角色配置。
        同伴名单只认 character.rpy 里 role="companion" 的角色，脚本里不再留任何角色占位。
        「初始角色」由 roster.starting 标记，开局就把运行时状态置为已入队，
        好感度取角色表里的基准值 —— 名录与战斗读到的永远是同一份状态。"""
        out = {}
        for c in chars_with_role("companion"):
            cid = c["id"]
            assist_name, assist_power = char_assist(cid)
            sat_max = sat_max_of(cid)
            npc = SpecialNPC(cid, c.get("name") or cid, assist_name,
                             assist_power, h_max_pleasure=sat_max)
            roster = c.get("roster") or {}
            npc.affection = int(roster.get("affection", 0) or 0)
            npc.is_recruited = bool(roster.get("starting", False))
            out[cid] = npc
        return out


# ---------------- 全局状态 ----------------

default player = Player()

default npc_db = build_npc_db()

default recruited_npcs = initial_party_ids()   # 已入队 NPC 的 id 列表，普通战斗直接读这里

default inventory = {            # 简易背包：道具 id -> 数量
    "potion": 1
}

# 道具名字与描述不再写死：直接从 data/items.json 生成（见 15_bag.rpy 的 build_item_info），
# 任务日志、掉落播报、行囊详情读的都是同一份数据。
default item_info = build_item_info()

# 行囊搜索框里输入的字（输入框直接绑这个变量，改动即刷新列表）
default bag_query = ""
