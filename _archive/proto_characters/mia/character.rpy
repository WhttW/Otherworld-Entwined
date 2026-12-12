# characters/mia/character.rpy —— 米娅（星辉见习魔导）
# 名录数据来自 D:/DownLoad/code_artifact.html；头像来自该页面的 DiceBear 链接。

define mia = Character("米娅", color="#7dd3fc")

init -90 python:

    register_character(dict(
        id="mia",
        name="米娅",
        short="米娅",
        title="星辉见习魔导",
        role="roster",
        color="#7dd3fc",
        speaker="mia",
        assets=dict(avatar="avatar.png"),

        roster=dict(
            order=4,
            title="星辉见习魔导，元素奥术",
            location="高塔图书室",
            level=11,
            recruited=True,
            affection=78,
            subjugation=100,
            base_stats=roster_base(130, 115, 36, 10, 18, 10, 16),
            default_equip=dict(
                weapon="wp_astral_tome",
                armor="ar_starlight_robe",
                accessory="ac_dew_pendant",
                relic=None,
            ),
            combat_skills=[
                dict(name="烈焰飞弹", cost="MP 15", type="单体火属性", desc="发射三枚高热火球轰击目标，附带灼烧效果。"),
                dict(name="星陨术", cost="MP 28", type="全体范围", desc="召唤坠落星辰打击敌方全体，造成 190% 魔法伤害。"),
                dict(name="银河终焉协奏", cost="CP 100 (S技)", type="奥义全体", desc="引爆星辉魔力洪流，对敌方全体造成毁灭性打击。"),
            ],
            bond_traits=[
                dict(tag="特殊战斗定位", title="好奇心旺盛的魔导学徒", desc="会把亲密互动当成「魔力交换实验」，魔力共鸣越深，自身快感累积越快。"),
                dict(tag="被动羁绊加成", title="魔力循环", desc="双向交融类互动中，对方满足度的自然增长速度提升 15%。"),
            ],
        ),
    ))
