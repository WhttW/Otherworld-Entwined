# 06_village.rpy —— 村庄场景：地点数据表、场景导航界面、导航主循环
#
# 设计要点：
#   1. 地点用数据表描述，加新地点只需在 VILLAGE 里加一条 + 一张背景；
#   2. 导航界面只抛出两种动作：move（换地点）和 act（触发本地事件），
#      具体事件在 08_village_events.rpy 里实现，界面本身不含游戏逻辑。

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
            desc="货架上堆着药水、干粮和生锈的工具，老板在柜台后打瞌睡。",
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

    # 地点名与描写
    frame:
        xpos 56
        ypos 44
        xsize 800
        padding (30, 22)
        vbox:
            spacing 8
            text loc["name"] size 42 color "#ffffff"
            text loc["desc"] size 22 color "#c9c4dd"

    # 常驻状态条
    frame:
        xalign 0.97
        ypos 44
        xsize 470
        padding (26, 18)
        vbox:
            spacing 8
            text ("Lv.%d      金币 %d" % (player.level, player.gold)) size 24 xalign 1.0
            text ("HP %d / %d" % (player.hp, player.max_hp)) size 20 xalign 1.0
            bar value StaticValue(player.hp, player.max_hp) xsize 418 ysize 14 xalign 1.0
            text ("MP %d / %d" % (player.mp, player.max_mp)) size 20 xalign 1.0
            bar value StaticValue(player.mp, player.max_mp) xsize 418 ysize 10 xalign 1.0

    # 左下：本地交互
    vbox:
        xpos 56
        yalign 0.88
        spacing 14
        if loc_id == "home":
            textbutton "睡一觉（回满 HP/MP，自动存档）" action Return(("act", "sleep"))
        elif loc_id == "square":
            textbutton "和艾琳说话" action Return(("act", "elin"))
        elif loc_id == "shop":
            textbutton "看看货架" action Return(("act", "shop"))
        elif loc_id == "gate":
            textbutton "走进森林外围" action Return(("act", "forest"))
        textbutton "查看状态" action Return(("act", "status"))

    # 右下：去其它地方
    vbox:
        xalign 0.97
        yalign 0.88
        spacing 14
        for tid in loc["exits"]:
            textbutton ("前往 " + VILLAGE[tid]["name"]):
                action Return(("move", tid))
                xalign 1.0
                text_color "#a678ff"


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
        "广场的井边站着一个人影。"
        "紫色短发，背着一只鼓鼓的药囊，正低头把草药捆成一小把一小把。"
        "她抬眼扫了你一下，目光在你腰间的短剑上停了半秒，又低回去。"
    return
