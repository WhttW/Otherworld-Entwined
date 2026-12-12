# 12_sp_battle_screen.rpy —— 特殊战斗界面（属性硬抗 + 自主掌控节奏）
#
# 画面分区：
#   · 正中央：当前体位的循环动画，按原生比例居中、直接播放（横屏竖屏都不用改布局）；
#   · 右上：她的「满足度」（填满 = 你赢）+ 奖励关进度（入队后才有，不影响队伍）；
#   · 右侧：她的立绘 + 深木金边气泡，反馈她的动情与挑衅；
#   · 底部正中：主角「射精值」（填满 = 你输）+ 当前抗性；
#   · 左侧：可折叠的操作栏（冷静忍耐 / 主动爱抚 / 加速迎合），收起后就是纯观赏模式。
#
# 严格回合制：玩家出手一次 → 中央动画先停住（只有立绘和台词）→ 一秒后她换招还手、
# 动画从头开始播，这段演出（HB_TURN_LOCK）里按钮是锁死的，点不动；玩家不出手，她就再不
# 主动出招，只有自然增长在慢慢爬，一直等到分出胜负。心跳定时器负责推进这些真实时间。

# 视频切换的软过渡：出现时淡入、停住时淡出，避免硬切时那一下「闪」
transform hb_video_show:
    alpha 0.0
    linear 0.30 alpha 1.0

transform hb_video_hide:
    alpha 1.0
    linear 0.14 alpha 0.0


# 右侧立绘站位：位置与缩放来自 04_h_battle.rpy 的 HB_CHAR_SEAT（所有角色一套），
# 不读角色配置里的 seat —— 立绘按统一标准制作，没有人需要单独调位置。
transform hb_char_seat(x=0.885, z=0.72, yo=171):
    xanchor 0.5
    xpos x
    yanchor 1.0
    ypos 1.0
    zoom z
    yoffset yo


screen hb_battle_screen():
    tag hb_battle
    modal True
    zorder 60

    # 战场背景来自角色配置；立绘站位用全局标准
    $ _hc = char_h(hb_npc.id if hb_npc else "")
    add VILLAGE[_hc.get("battle_bg") or "shop"]["bg"]
    if char_image(hb_npc.id if hb_npc else "", "sprite"):
        add char_image(hb_npc.id, "sprite") at hb_char_seat(
            HB_CHAR_SEAT["x"], HB_CHAR_SEAT["zoom"], HB_CHAR_SEAT["yoffset"])

    # ================= 心跳：挂机增长与他出招都靠它 =================
    if not hb_result:
        timer HB_PULSE_TIME repeat True action Function(hb_pulse, _update_screens=False)

    # ================= 中央：当前体位的循环动画 =================
    # 玩家出手后先停住这一秒（只留立绘与台词），她说完台词再从头播放新的招式
    $ _hb_at = hb_video_hide if hb_movie_off else hb_video_show
    add hb_movie_disp() at _hb_at:
        align (0.5, 0.5)

    # ================= 右上：满足度 + 奖励关 =================
    frame:
        style "fantasy_panel_sm"
        xanchor 1.0
        xpos 1.0
        xoffset -26
        ypos 18
        padding (26, 12)
        vbox:
            spacing 6
            hbox:
                spacing 12
                text (hb_npc.name if hb_npc else "同伴"):
                    style "fantasy_value_text" size 22 yalign 0.5
                text "满足度" size 20 color "#e8c48a" bold True yalign 0.5 outlines [(2, "#120d09", 0, 0)]
                use nb_gauge(hb_npc.h_pleasure if hb_npc else 0, hb_sat_max(), 200, 22, "red")
                text ("%d/%d" % (int(hb_npc.h_pleasure) if hb_npc else 0, hb_sat_max())):
                    style "fantasy_value_text" size 19 yalign 0.5
            hbox:
                spacing 8
                text "奖励关" size 17 color "#c8a96e" bold True yalign 0.5 outlines [(1, "#120d09", 0, 0)]
                hbox:
                    spacing 5
                    yalign 0.5
                    for _i in range(HB_CHARM_MAX):
                        add Solid("#ffd573" if _i < hb_charm else "#8f7248"):
                            xysize (16, 16)
                text ("%d/%d" % (hb_charm, HB_CHARM_MAX)):
                    size 16 color "#9a8f7d" bold True yalign 0.5 outlines [(1, "#120d09", 0, 0)]

    # ================= 右侧：她的气泡（技能台词 / 你的操作反应） =================
    if hb_react:
        # ypos 0.305 是比例：气泡腔体（图中 y 1..87，屏幕 170..256）的中心
        # 正好在整张 145 高图的 0.305 处，配上 yanchor 0.5 就能按行数自动上下居中
        fixed:
            xanchor 0.5
            xpos 1690           # 框整体居中在她头部中心正上方
            ypos 169            # 尾巴尖刚好停在她头顶上方
            xysize (340, 145)
            add "images/ui/bubble_sm.png"       # 340x145，尾巴在右下
            text hb_react:
                xanchor 0.5
                xpos 170
                ypos 16             # 绝对像素：两行台词时上下留白接近相等
                xmaximum 300
                text_align 0.5
                size 19
                color "#f5efe6"
                bold True
                outlines [(2, "#120d09", 0, 0)]
                line_spacing 3

    # ================= 底部正中：主角 射精值 =================
    frame:
        style "fantasy_panel_sm"
        xalign 0.5
        yanchor 1.0
        ypos 1.0
        yoffset -20
        padding (26, 12)
        hbox:
            spacing 12
            text "主角" style "fantasy_value_text" size 22 yalign 0.5
            text "射精值" size 20 color "#f2a3c0" bold True yalign 0.5 outlines [(2, "#120d09", 0, 0)]
            use nb_gauge(player.pleasure, hb_ej_max(), 300, 22, "pink")
            text ("%d/%d" % (int(player.pleasure), hb_ej_max())):
                style "fantasy_value_text" size 19 yalign 0.5
            text ("抗性 %d%%" % int(round((1.0 - hb_resist()) * 100))):
                size 17 color "#9fd2c6" bold True yalign 0.5 outlines [(1, "#120d09", 0, 0)]

    # ================= 左侧：可折叠操作栏 =================
    if hb_fold:
        # 收起状态：只剩一块竖牌，点它再展开
        frame:
            background Frame("images/ui/panel_menu_sm.png", 32, 32)
            xpos 24
            ypos 296
            padding (10, 14)
            button:
                background None
                padding (0, 0)
                action SetVariable("hb_fold", False)
                vbox:
                    spacing 3
                    text "操" size 19 color "#e0b86b" bold True xalign 0.5 outlines [(1, "#120d09", 0, 0)]
                    text "作" size 19 color "#e0b86b" bold True xalign 0.5 outlines [(1, "#120d09", 0, 0)]
                    null height 4
                    text "展开" size 12 color "#c8a96e" bold True xalign 0.5 outlines [(1, "#120d09", 0, 0)]
    else:
        frame:
            background Frame("images/ui/panel_menu_md.png", 46, 46, 46, 46)
            xpos 24
            ypos 268
            padding (30, 26)
            vbox:
                spacing 8
                xsize 250
                hbox:
                    spacing 8
                    text (hb_npc.name + "　特殊战斗" if hb_npc else "特殊战斗"):
                        size 19 color "#e0b86b" bold True outlines [(2, "#120d09", 0, 0)]
                        xalign 0.0 yalign 0.5
                text hb_skill_label():
                    size 18 color "#e8dcc4" bold True outlines [(1, "#120d09", 0, 0)]
                # 状态区：固定占位。文字有增减都占同样高度，
                # 否则冒出一行「她的回合……」就会把下面的操作按钮整体往下挤。
                fixed:
                    xsize 250
                    ysize 46
                    vbox:
                        spacing 2
                        text (hb_state_text or ""):
                            size 16 color "#b8a98f" bold True outlines [(1, "#120d09", 0, 0)]
                            xmaximum 250
                        text (hb_turn_hint() or ""):
                            size 16 color "#ffbe7a" bold True outlines [(1, "#120d09", 0, 0)]
                            xmaximum 250
                fixed:
                    xsize 250
                    ysize 22
                    hbox:
                        spacing 8
                        if hb_guard_on():
                            text "抗压中" size 16 color "#9fd2c6" bold True outlines [(1, "#120d09", 0, 0)]
                        if hb_rush_on():
                            text "加速中" size 16 color "#ffbe7a" bold True outlines [(1, "#120d09", 0, 0)]
                        if hb_salve_on():
                            text "药效中" size 16 color "#c8b6ff" bold True outlines [(1, "#120d09", 0, 0)]
                        if hb_is_leech():
                            text "榨取阶段" size 16 color "#ff8fa8" bold True outlines [(1, "#120d09", 0, 0)]
                null height 2
                for _a in HB_ACTIONS:
                    button:
                        style "map_action_button"
                        xsize 250
                        padding (12, 8)
                        sensitive hb_can_act()
                        action Function(hb_do, _a["id"])
                        vbox:
                            xfill True
                            spacing 1
                            text _a["label"]:
                                size 20 bold True xalign 0.5 outlines [(2, "#120d09", 0, 0)]
                                color ("#f7efe0" if hb_can_act() else "#8a8073")
                            text _a["sub"]:
                                size 14 bold True xalign 0.5 outlines [(1, "#120d09", 0, 0)]
                                color ("#c8a96e" if hb_can_act() else "#6b6153")
                null height 2
                textbutton "收起操作栏":
                    style "map_action_button"
                    xsize 250
                    padding (10, 6)
                    text_size 16
                    action SetVariable("hb_fold", True)

    # ================= 结算 =================
    if hb_result:
        frame:
            style "fantasy_outer_frame"
            align (0.5, 0.62)
            xsize 760
            vbox:
                spacing 14
                xfill True
                text ("她先撑不住了" if hb_result == "win" else "你先撑不住了"):
                    size 38
                    color "#ffe4a3"
                    bold True
                    xalign 0.5
                    outlines [(2, "#120d09", 0, 0)]
                text ("她的呼吸终于乱了，靠回椅背松了手。" if hb_result == "win"
                      else "她收手时还笑了一下，像是早就知道会这样。"):
                    size 21
                    color "#e8dcc4"
                    bold True
                    xalign 0.5
                    text_align 0.5
                    xmaximum 640
                if hb_result == "win":
                    text ("奖励关 %d/%d　%s" % (hb_charm, HB_CHARM_MAX, hb_unlock_text())):
                        size 19
                        color "#ffd573"
                        bold True
                        xalign 0.5
                else:
                    text "忍住的下限来自属性：精力决定能扛几轮，忍耐决定每次挨多少。冷静技能可以立刻把耐力拉回来。":
                        size 18
                        color "#b8a98f"
                        bold True
                        xalign 0.5
                        text_align 0.5
                        xmaximum 640
                textbutton "结束":
                    style "map_action_button"
                    xalign 0.5
                    xsize 240
                    action Return(True)
