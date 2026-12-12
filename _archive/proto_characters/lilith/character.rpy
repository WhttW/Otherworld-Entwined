# characters/lilith/character.rpy —— 莉莉丝（暮色暗影游侠）
# 名录数据来自 D:/DownLoad/code_artifact.html；头像来自该页面的 DiceBear 链接。

define lilith = Character("莉莉丝", color="#c084fc")

init -90 python:

    register_character(dict(
        id="lilith",
        name="莉莉丝",
        short="莉莉丝",
        title="暮色暗影游侠",
        role="roster",
        color="#c084fc",
        speaker="lilith",
        assets=dict(avatar="avatar.png"),

        roster=dict(
            order=3,
            title="暮色暗影游侠，高速暴击",
            location="迷雾酒馆二楼",
            level=13,
            recruited=True,
            affection=62,
            subjugation=100,
            base_stats=roster_base(155, 65, 38, 14, 26, 18, 15),
            default_equip=dict(
                weapon="wp_shadow_daggers",
                armor="ar_dragon_leather",
                accessory="ac_wind_boots",
                relic=None,
            ),
            combat_skills=[
                dict(name="暗影突袭", cost="MP 14", type="高暴击单体", desc="绕至敌人盲区发动二连刺，暴击率额外 +25%。"),
                dict(name="剧毒烟雾弹", cost="MP 16", type="群体削弱", desc="投掷烟雾降低全体敌人命中与速度。"),
                dict(name="夜幕绝杀，千影", cost="CP 100 (S技)", type="奥义连斩", desc="化作无数暗影残像穿梭战场，造成 310% 致命一击。"),
            ],
            bond_traits=[
                dict(tag="特殊战斗定位", title="狡黠主动的夜间猎手", desc="喜欢用指尖与吐息戏弄猎物，节奏明快，单次技能爆发刺激值极高。"),
                dict(tag="被动羁绊加成", title="夜行者直觉", desc="触发「加速迎合」指令时，双方进度条推进效率额外提高 20%。"),
            ],
        ),
    ))
