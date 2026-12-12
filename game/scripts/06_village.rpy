# 06_village.rpy —— 村庄场景：地点数据表、场景导航界面、导航主循环
#
# 设计要点：
#   1. 地点用数据表描述，加新地点只需在 VILLAGE 里加一条 + 一张背景；
#   2. 导航界面只抛出两种动作：move（换地点）和 act（触发本地事件），
#      具体事件在 08_village_events.rpy / 11_npcs.rpy 里实现，界面本身不含游戏逻辑；
#   3. 一个地点可以同时站多个 NPC（NPC_PLACEMENT，见 11_npcs.rpy），点谁就和谁说话。

init python:
    # 地点表：name 显示名，bg 背景图，desc 一句话描写，exits 可去的地方
    VILLAGE = {
        "home": dict(
            name="家", bg="bg_home",
            desc="木屋不大：一张床、一张桌子、一口见底的水缸。",
            exits=["square"],
        ),
        "square": dict(
            name="村中心广场", bg="bg_square",
            desc="石板铺的小广场，中间是一口老井，井边晒着几筐草药。",
            exits=["home", "shop", "gate"],
        ),
        "shop": dict(
            name="杂货铺", bg="bg_shop",
            desc="货架上堆着药水、干粮和生锈的工具，柜台后有人正打着算盘。",
            exits=["square"],
        ),
        "gate": dict(
            name="村口", bg="bg_gate",
            desc="半人高的木栅栏外面就是森林，风里带着湿土和腐叶的味道。",
            exits=["square"],
        ),
    }

    def village_party_lines():
        """已收服同伴的展示文本（状态页用）"""
        return ["%s（%s）" % (npc_db[i].name, npc_db[i].assist_skill_name)
                for i in recruited_npcs if i in npc_db]

    def village_npc_img(npc):
        """立绘选择：已收服的同伴换成更亲近的表情"""
        if npc.get("img_friendly"):
            entry = npc_db.get(npc["id"]) if isinstance(npc_db, dict) else None
            if entry is not None and getattr(entry, "is_recruited", False):
                return npc["img_friendly"]
        return npc["img"]


image npc_glow_anim:
    "images/ui/panels/npc_glow.png"
    alpha 0.35
    block:
        linear 1.8 alpha 0.62
        linear 1.8 alpha 0.35
        repeat


# ---------------- 村庄状态 ----------------

default village_loc = "home"
default village_flags = {
    "elin_met": False,          # 是否已经和艾琳照过面
    "shop_visited": False,      # 是否第一次进杂货铺
}


# ---------------- 场景导航界面 ----------------

screen village_screen(loc_id):
    modal True

    default loc = VILLAGE[loc_id]

    add loc["bg"]

    # ================= 顶部左侧：地点标题卡片（地图卷轴 + 名称） =================
    frame style "fantasy_panel_sm":
        xpos 28 ypos 22
        hbox:
            spacing 14
            add "images/ui/icons/icon_map_scroll.png" xysize (58, 58) yalign 0.5
            text loc["name"] style "fantasy_title_text" size 32 yalign 0.5

    # ================= 左上：追踪中的任务（接了任务才会出现） =================
    if quest_tracked and quest_is_active(quest_tracked):
        $ _tq = quest_get(quest_tracked)
        frame style "fantasy_panel_sm":
            xpos 28 ypos 132
            xsize 448
            padding (34, 16)
            vbox:
                spacing 4
                text ("追踪：" + _tq.title):
                    size 21 color "#ffd573" bold True outlines [(2, "#120d09", 0, 0)]
                for _t, _h, _n, _ok in quest_obj_lines(_tq):
                    text ("%s　%d / %d" % (_t, _h, _n)):
                        size 19
                        color ("#8fd08a" if _ok else "#e8dcc4")
                        bold True
                        outlines [(2, "#120d09", 0, 0)]

    # ================= 顶部中间：快捷功能图标按钮（背包 / 任务 / 头盔=角色状态） =================
    hbox:
        xalign 0.5 ypos 24
        spacing 16
        for _btn, _alt, _act in [
            ("images/ui/buttons/btn_bag.png", "背包", "bag"),
            ("images/ui/buttons/btn_quest.png", "任务", "quests"),
            ("images/ui/buttons/btn_equip.png", "查看状态", "status"),
        ]:
            button:
                action Return(("act", _act))
                alt _alt
                tooltip _alt
                add _btn xysize (72, 72)

        # 冒险者名录：角色总览、详情、换装（不额外设计图标，直接用一个文字按钮）
        textbutton "冒险者名录":
            style "roster_button"
            ysize 72
            yalign 0.5
            action Return(("act", "roster"))

    # ================= 顶部右侧：状态面板（HP / MP / 金币） + 小地图 =================
    hbox:
        xanchor 1.0 xpos 1.0 xoffset -28 ypos 22
        spacing 14

        # 状态卡：心形 HP、宝石 MP、金币
        frame style "fantasy_panel_sm":
            vbox:
                spacing 8
                hbox:
                    spacing 10
                    add "images/ui/status/status_hp.png" xysize (36, 36) yalign 0.5
                    bar:
                        value StaticValue(player.hp, player.max_hp)
                        xysize (214, 22) yalign 0.5
                        style "fantasy_hp_bar"
                hbox:
                    spacing 10
                    add "images/ui/status/status_mp.png" xysize (36, 36) yalign 0.5
                    bar:
                        value StaticValue(player.mp, player.max_mp)
                        xysize (214, 22) yalign 0.5
                        style "fantasy_mp_bar"
                hbox:
                    spacing 10
                    add "images/ui/status/status_gold.png" xysize (36, 36) yalign 0.5
                    text ("{:,} G".format(player.gold) + "      Lv." + str(player.level)):
                        style "fantasy_value_text" size 22 yalign 0.5

        # 小地图装饰
        frame style "fantasy_panel_sm":
            xysize (140, 140)
            add "images/items/item_map.png" xysize (100, 100) align (0.5, 0.5)

    # ================= 场景角色：立绘 + 点击交谈 =================
    # 按钮位置固定：早先「悬停上浮 8px」会把命中区一起挪走，
    # 鼠标停在边缘时会 hover→上移→失焦→回落→再 hover 反复抖动，这里不再位移。
    for _n, _nx, _nz in village_layout(loc_id):
        $ _nimg = village_npc_img(_n)

        button:
            xanchor 0.5
            xpos _nx
            yanchor 1.0
            ypos 1.0
            yoffset -14
            padding (0, 0)
            background None
            alt ("和" + _n["name"] + "说话")
            action Return(("act", _n["act"]))
            add _nimg zoom _nz

        # 头顶任务标记：! 可接任务 / ? 进行中或可交付 / 红心 可收服
        # 标记 160px 图按 0.5 缩到 80px 高，底边落在 y286，与头部（内容顶 ~305）留出空隙
        $ _mk = npc_quest_marker(_n["id"])
        if _mk:
            add QUEST_MARKER_IMG[_mk] at npc_marker_bob:
                xanchor 0.5
                xpos _nx
                ypos 206
                zoom 0.5

    # ================= 底部左侧：地点描写 =================
    frame style "fantasy_outer_frame":
        xpos 28 yanchor 1.0 ypos 1.0 yoffset -24
        xsize 620 ysize 132
        text loc["desc"] style "fantasy_body_text" size 20 align (0.5, 0.5) text_align 0.5 xmaximum 520

    # ================= 左下：本地互动（在描写框上方） =================
    if loc_id != "square":
        vbox:
            xpos 28 yanchor 1.0 ypos 1.0 yoffset -186
            spacing 10
            if loc_id == "home":
                textbutton "睡一觉（回满状态）":
                    style "map_action_button"
                    tooltip "回满 HP/MP，并自动存档"
                    action Return(("act", "sleep"))
            elif loc_id == "shop":
                textbutton "看看货架" style "map_action_button" action Return(("act", "shop"))
            elif loc_id == "gate":
                textbutton "走进森林外围" style "map_action_button" action Return(("act", "forest"))

    # ================= 右下：可前往（纯文字紧凑列表） =================
    frame style "fantasy_panel_sm":
        xanchor 1.0 xpos 1.0 xoffset -24 yanchor 1.0 ypos 1.0 yoffset -24
        xsize 220
        padding (34, 28)
        vbox:
            spacing 6
            text "可前往" style "fantasy_title_text" size 20 xalign 0.5
            for tid in loc["exits"]:
                textbutton VILLAGE[tid]["name"]:
                    style "nav_compact_button"
                    alt ("前往 " + VILLAGE[tid]["name"])
                    action Return(("move", tid))


# ---------------- 导航主循环 ----------------

label village_start(loc_id="home"):
    $ village_loc = loc_id
    jump village_loop


label village_loop:
    call screen village_screen(village_loc)

    $ vc_picked = _return if isinstance(_return, tuple) else ("", "")
    $ vc_kind = vc_picked[0]
    $ vc_arg = vc_picked[1]

    if vc_kind == "move":
        $ village_loc = vc_arg
        call village_on_enter(vc_arg)
    else:
        call village_do(vc_arg)

    jump village_loop


# 进入某个地点时的首次事件
label village_on_enter(loc_id):
    if loc_id == "square" and not village_flags["elin_met"]:
        scene expression VILLAGE["square"]["bg"]
        "广场的井边站着两个人影。"
        "一个是背着药囊的紫发女人，正低头把草药捆成一小把一小把。"
        "另一个是白须的老者，拄着一根发亮的木杖，站在井沿边看水。"
        "她抬眼扫了你一下，目光在你腰间的短剑上停了半秒，又低回去。"
    return
