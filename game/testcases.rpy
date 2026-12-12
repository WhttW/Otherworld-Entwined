# testcases.rpy —— 自动化冒烟测试（命令行：renpy.exe <项目目录> test）
# 仅开发期使用，不参与正式游戏流程。

testcase default:
    # 全量 `test` 会把所有 testcase 放在同一进程里依次跑，先回主菜单保证互不干扰
    $ renpy.full_restart()
    $ _test.transition_timeout = 0.05
    # 单步等待超时设为 20s：首次冷启动要重编译脚本 + 重新生成 GUI 图，5s 默认值会偶然超时
    $ _test.timeout = 20

    # 主菜单 -> 开场剧情 -> 村庄
    click "开始游戏"
    advance until screen "village_screen"

    # 家中：睡觉（回满 + 自动存档）
    click "睡一觉（回满状态）"
    advance until screen "village_screen"

    # 前往广场（首次进入触发旁白）
    click "前往 村中心广场"
    advance until screen "village_screen"

    # 与艾琳相遇 -> 切磋 -> 收服
    $ dev_recruit("elin")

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

    # 广场 -> 村口 -> 森林战斗（逐回合手动普攻打完）
    click "前往 村中心广场"
    advance until screen "village_screen"
    click "前往 村口"
    advance until screen "village_screen"
    click "走进森林外围"
    advance until screen "nb_battle_screen"
    for i in range(30):
        if eval nb_phase != "player":
            break
        click "选择 艾琳"
        click "普攻"
        pause 0.2
    advance until screen "village_screen"

    # 收服后应能正常回到村庄循环
    click "前往 村中心广场"
    advance until screen "village_screen"

