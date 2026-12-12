# characters/elin/character.rpy —— 艾琳（落叶村草药师）
#
# 角色文件只写**身份、素材、id**，不写技能本体：
#   · 技能（名字/消耗/数值/描述）全部在 data/skills.json，这里只登记 id；
#   · 特殊战斗招式同样只写 id，另外挂上她自己的动画与台词（素材与配音属于角色）；
#   · 站位 / 缩放不写在这里 —— 立绘按统一标准制作，所有角色共用一套站位参数。
# 台词统一不写「」，显示时由 char_h_line() 补上，避免两边风格不一致。
#
# 数值说明（特殊战斗），这些数值现在都在 skills.json 的 hb_skills 里：
#   player_ejac_burst  她这一招一次性推高主角射精条的量（再乘主角抗性）
#   self_sat_burst     她自己的满足度涨幅（单向技为 0）
#   tick_ejac/tick_sat 这一招持续播放期间，每次自然增长的量

define elin = Character("艾琳", color="#c9a4ff")


init -90 python:

    register_character(dict(

        id="elin",
        name="艾琳",
        short="艾琳",
        title="落叶村草药师",
        role="companion",
        color="#c9a4ff",
        speaker="elin",
        map_location="village_shop",
        default_unlocked=False,

        # ---- 立绘：文件名相对本角色的 images/（规格见 docs/CHARACTER_SPEC.md）----
        assets=dict(
            portrait="char_elin_normal.png",
            portrait_friendly="char_elin_smile.png",
            portrait_angry="char_elin_angry.png",
            sprite="char_elin_smile.png",            # 特殊战斗右侧立绘
            avatar="avatar.png",                    # 冒险者名录头像（由统一窗口从立绘裁出）
        ),

        # ---- 普通战斗：出战立绘 / 面板 / 技能 id ----
        normal_battle=dict(
            back_sprite="elin_back.png",

            # 1 级基准面板；等级成长曲线统一由 03_normal_battle.rpy 的 NB_ALLY_GROWTH 给
            max_hp=140,
            max_mp=90,
            atk=24,
            def_=10,

            assist_skill="as_starlight_heal",
            skills=["sk_herb_throw", "sk_healing_wind", "sk_star_blessing"],
            special="sp_nature_revival",
        ),

        # ---- 特殊战斗 ----
        h_battle=dict(
            subjugation_reward=40,
            defeat_affection_ratio=0.3,

            # 开场用哪一招（id 必须在这名角色的 binds 里）
            opening_skill="hb_warm_oil_hand",

            # 战场背景地点（VILLAGE 的 key）。立绘站位由 HB_CHAR_SEAT 统一给，不在这里写
            battle_bg="shop",

            # 招式：只写「哪一招 + 她的动画 + 她的话」
            binds=[
                dict(
                    skill="hb_warm_oil_hand",
                    videos=["h_hand_front.webm", "h_hand_closeup.webm", "h_hand_side.webm"],
                    cast_lines=[
                        "乖乖别动哦，涂了草药油，很快会舒服起来的~",
                        "掌心已经滑溜溜的了……这样上下揉弄，感觉如何？",
                        "脉搏跳得好快呢，再多涂一点温热的精油吧♪",
                    ],
                ),
                dict(
                    skill="hb_mint_kiss",
                    videos=["h_kiss_1.webm", "h_kiss_2.webm"],
                    cast_lines=[
                        "唔……嘴唇好烫。只是亲一下，心跳怎么就这么快了？",
                        "嗯啾……薄荷的甜味，有没有让你觉得晕乎乎的？",
                        "不许闭眼躲开哦，再让我多亲一会儿……♡",
                    ],
                ),
                dict(
                    skill="hb_acupoint_tease",
                    videos=["h_finger_1.webm", "h_hand_closeup.webm"],
                    cast_lines=[
                        "草药师最清楚哪里怕刺激……看，果然抖了一下呢♪",
                        "指腹按住这里打圈……腰都要软掉了吧？",
                        "这个敏感点可不能乱碰，我会帮你好好疏通一下~",
                    ],
                ),
                dict(
                    skill="hb_body_rub",
                    videos=["h_press_1.webm", "h_press_2.webm"],
                    cast_lines=[
                        "嗯啊……连我自己也跟着热起来了，你快忍不住了吧？",
                        "隔着布料磨蹭的感觉好清晰……胸口也被蹭得好痒……",
                        "把整个人的重量都压上来咯，感受到了吗？",
                    ],
                ),
                dict(
                    skill="hb_rosemary_frenzy",
                    videos=["h_finish_2.webm", "h_finish_2b.webm"],
                    cast_lines=[
                        "哈啊……香气把脑子弄晕了……不许再忍，全交给我吧♡",
                        "已经停不下来了……一起变得奇怪也没关系吧……♡",
                    ],
                ),
            ],

            dialogues=dict(
                battle_start=[
                    "既然落到我手里，就乖乖放松下来吧，我会温柔照顾你的~",
                    "今天的诊察时间开始咯，可不许中途逃跑哦♪",
                ],
                rematch_start=[
                    "上次那么快就认输，今天还敢来？我可要拿出更厉害的招式了~",
                    "又来找我复诊了吗？这次可不会轻易放过你呢♪",
                ],

                # 两条槽跨过 50% / 80% 时的局势台词（各弹一次）
                player_ejac_50=[
                    "呼呼，表情已经开始勉强了呢，这才刚刚开始哦？",
                    "呼吸变得好沉重呀，已经累积一半了吗？",
                ],
                player_ejac_80=[
                    "已经快到极限了吧？舒服地交出来也没关系哦♡",
                    "稍微碰一下就会溢出来呢……随时投降都可以哦？",
                ],
                self_sat_50=[
                    "嗯唔……明明是我占上风，怎么身体反而越来越热了……",
                    "呼啊……草药的香气，好像连我自己也吸入太多了……",
                ],
                self_sat_80=[
                    "不行了……脑子里全白茫茫的……再被欺负下去的话……♡",
                    "哈啊、哈啊……身体好软，快要被你彻底融化掉了……",
                ],

                # 玩家指令的反应：low = 她还没到一半，high = 已经动情
                on_player_calm_low=[
                    "诶——居然还能深呼吸稳住吗？真是个顽强的病人呢~",
                    "想靠调整呼吸拖延时间？那我可要加大剂量咯？",
                    "越是忍耐，待会爆发的时候就会越舒服哦~",
                ],
                on_player_calm_high=[
                    "唔……我都这么努力了，你还故意放慢节奏……好过分……",
                    "不要趁这个时候冷静下来呀，人家现在正难受着呢……",
                ],
                on_player_tease_low=[
                    "呀啊！手、手往哪里摸呢，现在是我在治疗你哦？",
                    "哇啊，突然袭击可不公平，那里很敏感的……",
                    "唔嗯……动作这么熟练，平时没少欺负女孩子吧？",
                ],
                on_player_tease_high=[
                    "啊嗯……那里被揉得好软……力气要被你揉散了♡",
                    "呀啊——别用那种指法，脑袋要变奇怪了……♡",
                    "呜呜……再这样揉下去，真的要先一步认输了……",
                ],
                on_player_rush_low=[
                    "哇啊，突然这么主动……想比比谁先撑不住吗？我可不会输！",
                    "节奏一下子变得好快！当心你自己先撑不住哦？",
                ],
                on_player_rush_high=[
                    "呀啊——太、太快了！这样下去两个人都要坏掉的……♡",
                    "哈啊——！不要这么猛烈地撞上来，受不了了……♡",
                ],
                on_player_salve_low=[
                    "等、等一下！那是没稀释的浓缩安神膏，不能涂在那里啊！",
                    "哇啊，怎么抢我的药瓶用……皮肤凉凉的又开始发热了……",
                ],
                on_player_salve_high=[
                    "呜呜……皮肤变得好敏感，随便碰一下就受不了了……",
                    "药效全散开了……呀啊，光是吹到风都觉得好酥麻……♡",
                ],

                # 玩家一直不动（技能持续期间）
                on_idle_low=[
                    "一动不动地任人摆布吗？那就让我照料你到投降为止吧♪",
                    "乖乖躺好不动真省心呢，那就慢慢享受吧~",
                ],
                on_idle_high=[
                    "哈啊……就算你什么都不做，光靠这样磨蹭我也快到极限了……",
                    "唔嗯……明明你都不动，为什么我自己却停不下来……",
                ],

                player_defeat=[
                    "呀啊——这么快就交出来了？耐力还得练，下次再来复诊吧。",
                    "呼呼，彻底缴械投降了呢，今天就好好休息吧♪",
                ],
                player_victory=[
                    "啊哈啊——要去了……本想让你投降，反倒是我先没力气了……",
                    "嗯啊啊——输、输给你了……全身一点力气都使不出来……",
                ],
            ),
        ),

        # ---- 在村庄里的出现方式（新增角色填好这里就会自动出现在场景里） ----
        village=dict(
            label="village_elin",
            places=[
                dict(loc="square", x=0.36, act="elin", friendly=True),
            ],
        ),

        # ---- 冒险者名录面板（角色面板总览 / 详情 / 换装） ----
        # 等级跟主角同级、hp/mp/atk/def 取 normal_battle —— 这里不再写第二份数值。
        roster=dict(
            order=1,
            starting=True,          # 初始角色：开局就在队里（入队走对话，不靠特殊战斗）
            title="落叶村草药师，治愈辅助",
            location="落叶村诊所",
            affection=85,
            extra_stats=dict(spd=16, crit=6, endurance=22),
            default_equip=dict(
                weapon="wp_herb_staff",
                armor="ar_herbalist_apron",
                accessory="ac_dew_pendant",
                relic="rl_aroma_censer",
            ),
            # 名录里的「战斗技能与S技」不用另写，由 normal_battle 的 id 从 skills.json 解析出来
            bond_traits=[
                dict(tag="特殊战斗定位", title="温和催情与节奏掌控者", desc="擅长使用温热草油与薄荷气息引导对手，自身满足度升高后会因药香变得格外敏感。"),
                dict(tag="被动羁绊加成", title="草药调理心得", desc="在战斗 H 中使用「冷静/忍耐」或「草药反制」时，额外提供 +15% 精神耐力减伤。"),
            ],
        ),

        # 任务仍由 scripts/10_quests.rpy 统一管理，这里登记该角色挂的任务 id
        quests=[],
    ))
