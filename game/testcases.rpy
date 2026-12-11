# testcases.rpy —— 自动化冒烟测试（命令行：renpy.exe <项目目录> test）
# 仅开发期使用，不参与正式游戏流程。

testcase default:
    $ _test.transition_timeout = 0.05

    # 主菜单 -> 开场剧情 -> 村庄
    click "开始游戏"
    advance until screen "village_screen"

    # 家中：睡觉（回满 + 自动存档）
    click "睡一觉（回满 HP/MP，自动存档）"
    advance until screen "village_screen"

    # 前往广场（首次进入触发旁白）
    click "前往 村中心广场"
    advance until screen "village_screen"

    # 与艾琳相遇 -> 切磋 -> 收服
    click "和艾琳说话"
    advance until screen "choice"
    click "「来吧。」"
    advance until screen "choice"
    click "迎上去（模拟战斗H胜利，收服 NPC）"
    advance until screen "village_screen"

    # 状态页
    click "查看状态"
    pause 0.4
    click "关闭"
    advance until screen "village_screen"

    # 杂货铺
    click "前往 杂货铺"
    advance until screen "village_screen"
    click "看看货架"
    advance until screen "shop_screen"
    click "离开"
    advance until screen "village_screen"

    # 广场 -> 村口 -> 森林战斗（自动战斗打完）
    click "前往 村中心广场"
    advance until screen "village_screen"
    click "前往 村口"
    advance until screen "village_screen"
    click "走进森林外围"
    advance until screen "nb_battle_screen"
    click "自动战斗：关"
    pause 12
    advance until screen "village_screen"

    # 收服后应能正常回到村庄循环
    click "前往 村中心广场"
    advance until screen "village_screen"

