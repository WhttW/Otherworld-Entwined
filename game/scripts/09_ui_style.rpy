# 09_ui_style.rpy —— 奇幻木质暗金风格 UI 样式
#
# 素材来源：
#   game/images/ui/panels/   —— 程序生成的木质+暗金面板/按钮/血条纹理
#   game/images/ui/buttons/  —— 成品方形木质图标按钮（bag/quest/equip/settings/pouch）
#   game/images/ui/icons/    —— 透明图标（地图卷轴 / 导航）
#   game/images/ui/status/   —— 透明状态图标（心/宝石/金币/剑/盾）
#
# 说明：所有纹理统一放在 images/ui/ 下，用相对路径字符串引用（Frame 九宫格拉伸）。

# 1. 通用雕花木框（素材包 D:/Game/UI/ui：
#    panel_menu_bg 640x640 缩小到 320x320（切边 46）用于大面板，
#    panel_menu_sm 230x230（切边 32）用于标题条 / 状态卡 / 导航等小面板）
style fantasy_outer_frame is frame:
    background Frame("images/ui/panel_menu_md.png", 46, 46)
    padding (44, 30)

style fantasy_panel_sm is frame:
    background Frame("images/ui/panel_menu_sm.png", 32, 32)
    padding (34, 18)

# 1b. 横条卡（名称+分割花纹，用于地点标题与数值栏）
style fantasy_title_card is frame:
    background Frame("images/ui/panel_status_bg.png", 68, 42, 68, 42)
    padding (30, 12)

# 2. 内层留白（透明，只负责内容与边框之间的间距）
style fantasy_inner_frame is frame:
    background None
    padding (6, 4)

# 3. 地图互动 / 移动按钮（素材包雕花按钮：深木常态、悬停暖金）
style map_action_button is button:
    background Frame("images/ui/btn_cmd_hover.png", 26, 10, 26, 10)
    hover_background Frame("images/ui/btn_cmd_idle.png", 26, 10, 26, 10)
    insensitive_background Frame("images/ui/btn_cmd_hover.png", 26, 10, 26, 10)
    padding (20, 12)
    xsize 320

style map_action_button_text is button_text:
    size 24
    color "#f7efe0"
    hover_color "#fff4cf"
    insensitive_color "#7c7364"
    bold True
    outlines [(2, "#120d09", 0, 0)]
    xalign 0.5
    text_align 0.5

# 4. 暖金标题文字（地点名、面板标题）
style fantasy_title_text is text:
    size 30
    color "#ffe4a3"
    bold True
    outlines [(2, "#120d09", 0, 0)]

# 5. 暖金说明文字（地点描写、正文）
style fantasy_body_text is text:
    size 20
    color "#e8dcc4"
    bold True
    outlines [(1, "#120d09", 0, 0)]

# 6. 数值/标签文字（HP、MP、等级、金币等，带描边保证任意背景可读）
style fantasy_value_text is text:
    size 20
    color "#f5efe6"
    bold True
    outlines [(2, "#120d09", 0, 0)]

# 7. 血条 / 蓝条（素材包进度条：左侧填充 + 右侧空凹槽）
style fantasy_hp_bar is bar:
    left_bar Frame("images/ui/bar_fill_red.png", 26, 4)
    right_bar Frame("images/ui/bar_slot_bg.png", 26, 4)

style fantasy_mp_bar is bar:
    left_bar Frame("images/ui/bar_fill_cyan.png", 26, 4)
    right_bar Frame("images/ui/bar_slot_bg.png", 26, 4)

# 7b. S技槽（CP）金色条
style fantasy_cp_bar is bar:
    left_bar Frame("images/ui/bar_fill_gold.png", 26, 4)
    right_bar Frame("images/ui/bar_slot_bg.png", 26, 4)

# 8. 导航目的地按钮（纯文字紧凑条，用于右下角"可前往"）
#    注意：textbutton 的文字样式名 = 按钮样式名 + "_text"，两者必须成对命名
style nav_compact_button is button:
    # 外层已有木质面板，按钮本身不再画框，只用文字 + 悬停高亮
    background None
    hover_background None
    padding (4, 4)
    xsize 146
    ysize 28
    xalign 0.5

style nav_compact_button_text is button_text:
    size 20
    color "#f5efe6"
    hover_color "#ffe4a3"
    bold True
    outlines [(2, "#120d09", 0, 0)]
    text_align 0.5
    xalign 0.5


# ================= 战斗界面（参考 COMMAND SELECT 布局） =================

# 9. 细金边框面板：敌我状态卡 / 指令面板 / 日志条
style nb_thin_frame is frame:
    background Frame("images/ui/panels/frame_thin.png", 16, 16)
    padding (18, 14)

# 10. 队伍卡片底板
style nb_card is frame:
    background Frame("images/ui/panels/card_dark.png", 16, 16)
    padding (14, 12)

# 11. 指令按钮（方形槽位，悬停变亮金）
style nb_cmd_button is button:
    background Frame("images/ui/panels/cmd_slot.png", 16, 16)
    hover_background Frame("images/ui/panels/cmd_slot_hover.png", 16, 16)
    insensitive_background Frame("images/ui/panels/cmd_slot.png", 16, 16)
    padding (10, 8)
    xysize (190, 128)

# 12. 小号文字（等级、数值、徽章）
style nb_small_text is text:
    size 16
    color "#f0e0c4"
    bold True
    outlines [(2, "#120d09", 0, 0)]

style nb_lv_text is text:
    size 22
    color "#ffcf7a"
    bold True
    outlines [(2, "#120d09", 0, 0)]

style nb_enemy_name is text:
    size 30
    color "#ff9a8a"
    bold True
    outlines [(2, "#120d09", 0, 0)]

style nb_ally_name is text:
    size 26
    color "#fff3dc"
    bold True
    outlines [(2, "#120d09", 0, 0)]

# 13. 右上角自动战斗小按钮（textbutton 的文字样式名必须成对）
style nb_small_button is button:
    background Frame("images/ui/panels/btn_nav.png", 34, 30)
    hover_background Frame("images/ui/panels/btn_nav_hover.png", 34, 30)
    padding (14, 6)

style nb_small_button_text is button_text:
    size 20
    color "#f5efe6"
    hover_color "#ffe4a3"
    outlines [(2, "#120d09", 0, 0)]
    xalign 0.5

# ================= 战斗 UI（素材包 v2，九宫格参数见 D:/Game/UI/UI_GUIDE.md） =================

# 14. 主底板：一级/二级操作栏与顶部战报框
style nb_panel_outer is frame:
    background Frame("images/ui/panel_menu_bg.png", 95, 95, 95, 95)
    padding (48, 36)

style nb_panel_inner is frame:
    background None
    padding (0, 0)

# 15. 指令按钮（普攻 / 技能 / S技 / 道具 / 逃跑）
#     注：素材包里两份文件的明暗是反的 —— btn_cmd_hover 是深木常态，
#         btn_cmd_idle 才是暖金发光态，这里按参考图的实际观感对应。
style nb_cmd_btn is button:
    background Frame("images/ui/btn_cmd_hover.png", 26, 10, 26, 10)
    hover_background Frame("images/ui/btn_cmd_idle.png", 26, 10, 26, 10)
    selected_background Frame("images/ui/btn_cmd_idle.png", 26, 10, 26, 10)
    selected_hover_background Frame("images/ui/btn_cmd_idle.png", 26, 10, 26, 10)
    insensitive_background Frame("images/ui/btn_cmd_hover.png", 26, 10, 26, 10)
    padding (22, 6)
    xysize (210, 48)

style nb_cmd_btn_text is button_text:
    size 24
    color "#f7efe0"
    hover_color "#fff4cf"
    selected_color "#fff4cf"
    insensitive_color "#7c7364"
    bold True
    outlines [(2, "#120d09", 0, 0)]
    text_align 0.5
    xalign 0.5
    yalign 0.5

# 16. 右下角指令按钮（状态栏开关）
style nb_corner_btn is button:
    background Frame("images/ui/btn_cmd_hover.png", 22, 8, 22, 8)
    hover_background Frame("images/ui/btn_cmd_idle.png", 22, 8, 22, 8)
    padding (22, 12)

style nb_corner_btn_text is button_text:
    size 22
    color "#f2ddb0"
    hover_color "#fff4cf"
    bold True
    outlines [(2, "#120d09", 0, 0)]
    yalign 0.5

# 17. 二级技能表：朴素暗木面板 + 单行条目（素材：D:/Game/UI/技能栏）
style nb_skill_panel is frame:
    background Frame("images/ui/skill_panel.png", 20, 20, 20, 20)
    padding (16, 12)

style nb_skill_row is button:
    background Frame("images/ui/skill_row.png", 26, 16, 26, 16)
    hover_background Frame("images/ui/skill_row_hover.png", 26, 16, 26, 16)
    insensitive_background Frame("images/ui/skill_row.png", 26, 16, 26, 16)
    padding (20, 8)
    xysize (250, 50)

style nb_skill_row_text is button_text:
    size 24
    color "#f2e6cf"
    hover_color "#ffe9b8"
    insensitive_color "#7c7364"
    bold True
    outlines [(2, "#120d09", 0, 0)]

# 18. 底部同伴状态卡
style nb_status_card is frame:
    background Frame("images/ui/panel_status_bg.png", 68, 42, 68, 42)
    padding (34, 10)

# 19. 进度条（凹槽 bar_slot_bg + 四色填充）
style nb_bar_red is bar:
    left_bar Frame("images/ui/bar_fill_red.png", 26, 4)
    right_bar Solid("#00000000")

# 特殊战斗里主角那条（品红）
style nb_bar_pink is bar:
    left_bar Frame("images/ui/bar_fill_pink.png", 26, 4)
    right_bar Solid("#00000000")

# 敌人牌匾上的窄血条：槽只有 12px 高，九宫格上下边框收窄到 3px，否则中间被压没
style nb_bar_enemy is bar:
    left_bar Frame("images/ui/bar_fill_red.png", 24, 3, 24, 3)
    right_bar Solid("#00000000")

style nb_bar_blue is bar:
    left_bar Frame("images/ui/bar_fill_blue.png", 26, 4)
    right_bar Solid("#00000000")

style nb_bar_cyan is bar:
    left_bar Frame("images/ui/bar_fill_cyan.png", 26, 4)
    right_bar Solid("#00000000")

style nb_bar_gold is bar:
    left_bar Frame("images/ui/bar_fill_gold.png", 26, 4)
    right_bar Solid("#00000000")


# 进度条组件：kind = red / blue / cyan / gold；slot=False 时不再叠凹槽（敌人牌匾自带）
screen nb_gauge(value, vmax, w, h, kind="red", slot=True):
    fixed:
        xysize (w, h)
        if slot:
            add Transform("images/ui/bar_slot_bg.png", xysize=(w, h))
        bar:
            value StaticValue(value, vmax)
            style ("nb_bar_" + kind)
            xsize w
            ysize h


# ================= 任务日志 =================

# 20. 任务列表行（深木常态，选中/悬停转暖金）
style quest_row is button:
    background Frame("images/ui/btn_cmd_hover.png", 20, 8, 20, 8)
    hover_background Frame("images/ui/btn_cmd_idle.png", 20, 8, 20, 8)
    selected_background Frame("images/ui/btn_cmd_idle.png", 20, 8, 20, 8)
    selected_hover_background Frame("images/ui/btn_cmd_idle.png", 20, 8, 20, 8)
    padding (18, 10)
    xsize 322
    ysize 86

style quest_row_text is button_text:
    size 21
    color "#f2e6cf"
    hover_color "#fff4cf"
    selected_color "#ffe9b8"
    bold True
    outlines [(2, "#120d09", 0, 0)]
