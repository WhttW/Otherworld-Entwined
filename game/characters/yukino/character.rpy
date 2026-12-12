# characters/yukino/character.rpy —— 雪之下雪乃
#
# 由 tools/import_character.py 从外部角色配置生成，之后按角色性格手工补齐。
# 数据布局与 elin/character.rpy 一致：身份、立绘、普通战斗、特殊战斗、名录。
#
# 记录（都不再是「自动保底」值）：
#   · 技能全部登记在 data/skills.json，这里只写 id：sk_frost_critique / sk_silent_blade /
#     sk_frost_wall / sp_absolute_zero / as_frost_insight / hb_private_tease / hb_oral_service /
#     hb_cowgirl_ride；数值节奏也随技能数据一起放在 JSON 里（压到参考的 40%）
#   · 初始配装按「迅捷剑士」定位：秘银骑士长剑 / 幼龙鳞片轻甲 / 疾风羽毛护符 / 黄金黎明圣杯
#   · 驻地改村口、特殊战斗背景改村口；立绘按统一标准制作，站位不再单独调
#   · 入队条件：交付 5 瓶治疗药水（任务 q_join_yukino，剧本在 dialogue.rpy）

define yukino = Character("雪之下雪乃", color="#7CA7D9")


init -90 python:

    register_character({
        "id": "yukino",
        "name": "雪之下雪乃",
        "short": "雪之下雪乃",
        "title": "冰之优等生",
        "role": "companion",
        "color": "#7CA7D9",
        "speaker": "yukino",
        "map_location": "",
        "default_unlocked": False,
        "description": "行事严谨冷静的黑发少女，言辞犀利却极易在被打破节奏时露出动摇。",

        "assets": {
            "portrait": "char_yukino_normal.png",
            "portrait_friendly": "char_yukino_smile.png",
            "portrait_angry": "char_yukino_angry.png",
            "sprite": "char_yukino_smile.png",
            "avatar": "avatar.png",
        },

        # ---- 普通战斗：1 级基准面板（等级成长统一由 03_normal_battle.rpy 给） ----
        "normal_battle": {
            "back_sprite": "char_yukino_back.png",
            "max_hp": 150,
            "max_mp": 110,
            "atk": 26,
            "def_": 16,

            "assist_skill": "as_frost_insight",
            "skills": ["sk_frost_critique", "sk_silent_blade", "sk_frost_wall"],
            "special": "sp_absolute_zero",
        },

        # ---- 特殊战斗（入队后的奖励关） ----
        "h_battle": {
            "opening_skill": "hb_private_tease",
            "battle_bg": "gate",

            "binds": [
                {
                    "skill": "hb_private_tease",
                    "videos": ["private_tease_1.webm", "private_tease_2.webm"],
                    "cast_lines": [
                        "只是看看就移不开视线了吗？你的忍耐力比我想象的还要差劲呢。",
                        "既然这么在意，我就稍微展示给你看好了……别在这里就缴械投降啊。",
                        "视线太露骨了。不过，你现在这副克制不住的样子，倒是意外地坦率。",
                        "呼吸乱了哦，现在就想认输的话，我可以随时停下来。",
                        "盯着这里看个不停……你的冷静难道只是装出来的吗？",
                    ],
                },
                {
                    "skill": "hb_oral_service",
                    "videos": ["oral_service_1.webm", "oral_service_2.webm", "oral_service_3.webm"],
                    "cast_lines": [
                        "唔……只是为了尽快结束这场无聊的对决，才勉强用嘴替你处理的。",
                        "别露出那种得意的表情，我很快就会让你彻底失去抵抗力的。",
                        "如果连这种程度都撑不住的话，劝你还是趁早认输比较好……嗯。",
                        "嗯唔……反应变得好敏感，快要忍不住了吧？",
                        "哈啊……明明已经绷得这么紧了，还想继续硬撑吗？",
                        "舌尖扫过这里的时候，你的腰都在抖呢……",
                    ],
                },
                {
                    "skill": "hb_cowgirl_ride",
                    "videos": ["cowgirl_ride_1.webm", "cowgirl_ride_2.webm", "cowgirl_ride_3.webm"],
                    "cast_lines": [
                        "既然单方面的试探解决不了你，那就由我亲自坐在上面主导节奏吧。",
                        "不要乱动……主动权在我手里，你只要老老实实被榨干就行了。",
                        "唔、进来了……别以为这样就能占到便宜，我会先让你溃败的。",
                        "哈啊……等等、不要突然往上顶……节奏会乱掉的！",
                        "唔嗯……明明是我在上面主导，为什么连我也变得这么热……",
                        "再这样摩擦下去的话……不，我绝对不会比你先投降的……！",
                    ],
                },
            ],

            "dialogues": {
                "battle_start": [
                    "想要让我屈服？真是有趣的提案，希望你的耐力配得上你的自信。",
                    "既然无法避免，那就让我来亲手终结你的妄想吧。",
                ],
                "on_player_calm_low": [
                    "哼，还在强行调整呼吸吗？拖延时间可改变不了结果。",
                    "刻意压低兴奋度……这种冷静倒是值得夸奖，不过能坚持多久呢？",
                ],
                "on_player_calm_high": [
                    "呼吸又稳回去了……这种时候还能把情绪收起来，真让人火大。",
                    "只是忍耐而已，别以为这样就算赢了我。",
                ],
                "on_player_tease_low": [
                    "唔……！别把视线和手往奇怪的地方放，太失礼了！",
                    "等、等一下……那里很敏感，不要故意针对那个位置……！",
                ],
                "on_player_tease_high": [
                    "呀……！我、我说了不要碰那里……你根本没在听吧！",
                    "别、别在这个时候碰那种地方……我会没办法思考的……",
                ],
                "on_player_rush_low": [
                    "呀啊……！突然加快动作未免太卑鄙了吧……！",
                    "停下、太深了……！你这家伙根本没打算让我保持冷静……！",
                ],
                "on_player_rush_high": [
                    "不行、这个速度……！再这样下去我会先——唔！",
                    "笨蛋、谁让你擅自加速的……！我的节奏全乱了……！",
                ],
                # 补的：她闻到草药味就知道你要干什么，嘴上从不认输
                "on_player_salve_low": [
                    "这股味道……草药？想靠这个让我先乱掉，太天真了。",
                    "你以为这种手段对我有用？……咳，别把药凑得这么近。",
                ],
                "on_player_salve_high": [
                    "等、等一下……这味道太浓了，脑子会变得奇怪……！",
                    "别、别再往这边扇了……！我承认，这招很卑鄙……",
                ],
                "player_ejac_50": [
                    "已经到极限了吧？表情完全绷不住了，干脆现在就交出来吧。",
                    "脉动变得好剧烈……再撑几秒你就要彻底败北了哦。",
                ],
                "player_ejac_80": [
                    "还差一点，你自己也知道吧？……那就别再硬撑了。",
                    "手在抖哦。都到这儿了，还指望我给你留体面吗？",
                ],
                "self_sat_50": [
                    "哈啊、哈啊……脑子一片空白……怎么会变得这么舒服……",
                    "不行、快要撑不住了……再继续下去，真的要被你彻底攻陷了……",
                ],
                "self_sat_80": [
                    "不要……别再动了……我、我已经连话都说不清楚了……",
                    "这种时候还盯着我看……你这人，真的很差劲……嗯、唔……",
                ],
                # 上一场输了以后再来，她有自己的一套「重新开始」
                "rematch_start": [
                    "又来了？看来上次的教训还不够。",
                    "你的表情比上次沉了一点……很好，那就让我确认一下是不是真的。",
                ],
                "player_victory": [
                    "哈啊……是我输了……没想到会被你逼到这种失态的地步……",
                    "身体完全使不上力气了……随你处置吧，这是败者应有的觉悟。",
                ],
                "player_defeat": [
                    "结束了呢。看来在这场较量里，先失去理智的是你。",
                    "真是彻底的完败啊。下次想要挑战我之前，记得先好好锻炼一下忍耐力。",
                ],
            },
        },

        # ---- 村庄：她站在村口，盯着林子的方向做记录 ----
        "village": {
            "label": "village_yukino",
            "places": [
                {"loc": "gate", "x": 0.52, "act": "yukino", "friendly": True},
            ],
        },

        # ---- 冒险者名录 ----
        # 等级跟主角同级、hp/mp/atk/def 取 normal_battle —— 这里不再写第二份数值。
        "roster": {
            "order": 2,
            "starting": False,
            "title": "冰之优等生，冷刃剑士",
            "location": "村口",
            "affection": 10,
            "extra_stats": {"spd": 10, "crit": 14, "endurance": 15},
            # 迅捷剑士的配装：长剑撑攻击、轻甲与护符堆速度与暴击、誓约圣杯收尾
            "default_equip": {
                "weapon": "wp_mithril_sword",
                "armor": "ar_starlight_robe",
                "accessory": "ac_wind_boots",
                "relic": "rl_oath_chalice",
            },
            "bond_traits": [
                {"tag": "特殊战斗定位", "title": "先瓦解、再支配",
                 "desc": "开场只用言语与视线磨掉对手的从容，等到自己坐上主导位才真正动手；"
                         "一旦被逼到失态，又会因为「不肯输」而变得格外敏感。"},
                {"tag": "相处方式", "title": "把条件说在前头",
                 "desc": "她从不白拿别人的东西，也不让人白拿她的。要她同行，得先证明你有余力替自己善后。"},
            ],
        },

        # 她挂的入队任务（脚本在 scripts/10_quests.rpy，条件见 dialogue.rpy）
        "quests": ["q_join_yukino"],
    })
