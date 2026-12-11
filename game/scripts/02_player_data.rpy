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


# ---------------- 全局状态 ----------------

default player = Player()

default npc_db = {
    "elin": SpecialNPC("elin", "艾琳", "星光治愈", 18)
}

default recruited_npcs = []      # 已收服 NPC 的 id 列表，普通战斗直接读这里

default inventory = {            # 简易背包：道具 id -> 数量
    "potion": 1
}

default item_info = {
    "potion": ("治疗药水", "恢复 50 点 HP"),
}
