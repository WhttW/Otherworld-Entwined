# characters/kael/character.rpy —— 凯恩（誓约见习骑士）
# 名录数据来自 D:/DownLoad/code_artifact.html；头像来自该页面的 DiceBear 链接。

define kael = Character("凯恩", color="#8ab4f8")

init -90 python:

    register_character(dict(
        id="kael",
        name="凯恩",
        short="凯恩",
        title="誓约见习骑士",
        role="roster",           # 只进名录，不影响 npc_db / 普通战斗队伍
        color="#8ab4f8",
        speaker="kael",
        assets=dict(avatar="avatar.png"),

        roster=dict(
            order=2,
            title="誓约见习骑士，前排守护",
            location="王都骑士团驻地",
            level=14,
            recruited=True,
            affection=70,
            subjugation=100,
            base_stats=roster_base(220, 45, 34, 26, 13, 8, 18),
            default_equip=dict(
                weapon="wp_mithril_sword",
                armor="ar_vanguard_plate",
                accessory="ac_iron_will_band",
                relic="rl_oath_chalice",
            ),
            combat_skills=[
                dict(name="裂空斩", cost="MP 10", type="单体物理", desc="凝聚斗气劈出剑气，造成 160% 物理伤害。"),
                dict(name="铁壁守护", cost="MP 14", type="防御增益", desc="举盾进入架势，自身防御力提升 40% 持续 2 回合。"),
                dict(name="圣光十字裁决", cost="CP 100 (S技)", type="奥义爆发", desc="以誓约之剑斩出黄金十字光辉，造成 280% 巨额伤害。"),
            ],
            bond_traits=[
                dict(tag="特殊战斗定位", title="直率热忱的忠诚护卫", desc="性格认真却容易害羞，面对突如其来的亲密攻势往往不擅长掩饰呼吸。"),
                dict(tag="被动羁绊加成", title="骑士精神", desc="全队物理防御力提升 8%，面对高压连击时拥有更高的基础耐力上限。"),
            ],
        ),
    ))
