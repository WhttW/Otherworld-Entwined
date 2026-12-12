# characters/luna/character.rpy —— 露娜（苍穹女武神，隐藏头目）
# 名录数据来自 D:/DownLoad/code_artifact.html；头像来自该页面的 DiceBear 链接。

define luna = Character("露娜", color="#ffd573")

init -90 python:

    register_character(dict(
        id="luna",
        name="露娜",
        short="露娜",
        title="苍穹女武神",
        role="roster",
        color="#ffd573",
        speaker="luna",
        assets=dict(avatar="avatar.png"),

        roster=dict(
            order=5,
            title="苍穹女武神，隐藏头目",
            location="云端神殿遗迹",
            level=15,
            recruited=False,
            affection=40,
            subjugation=60,
            base_stats=roster_base(240, 85, 44, 22, 23, 15, 25),
            default_equip=dict(
                weapon="wp_valkyrie_spear",
                armor="ar_dragon_leather",
                accessory="ac_crimson_ring",
                relic="rl_sage_stone",
            ),
            combat_skills=[
                dict(name="圣枪穿刺", cost="MP 16", type="破甲单体", desc="无视目标 30% 防御力的神圣突刺。"),
                dict(name="战女神庇护", cost="MP 22", type="全队强化", desc="展开金色羽翼光环，提升全队攻击与速度。"),
                dict(name="终焉，英灵殿之光", cost="CP 100 (S技)", type="奥义裁决", desc="降下苍穹雷霆圣枪，造成 340% 超高倍率伤害。"),
            ],
            bond_traits=[
                dict(tag="特殊战斗定位", title="高傲凛然的圣殿守护者", desc="收服度达到 100% 后方可正式入队。攻势凌厉，需要极高的「精神耐力」才能正面抗衡。"),
                dict(tag="收服解锁条件", title="云端神殿试炼", desc="当前收服度 60/100，在神殿遗迹再次赢下特殊对决即可完全收服。"),
            ],
        ),
    ))
