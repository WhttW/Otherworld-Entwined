## 项目级配置：异世界：纠缠

define config.name = _("异世界：纠缠")

## 主菜单是否显示标题
define gui.show_name = True

define config.version = "0.2.0"

define gui.about = _p("""
异世界冒险 RPG —— 第一章：边境村庄「托兰」。

本阶段内容：村庄场景导航、出生剧情、与药师艾琳的相遇与收服、
森林外围的普通回合制战斗。所有画面均为纯色占位，不依赖外部素材。
""")

define build.name = "Otherworld-Entwined"

## 音频通道
define config.has_sound = True
define config.has_music = True
define config.has_voice = False

## 转场
define config.enter_transition = dissolve
define config.exit_transition = dissolve
define config.intra_transition = dissolve
define config.after_load_transition = None
define config.end_game_transition = None

## 对话框显隐
define config.window = "auto"
define config.window_show_transition = Dissolve(.2)
define config.window_hide_transition = Dissolve(.2)

## 偏好默认值
default preferences.text_cps = 45
default preferences.afm_time = 15

## 存档目录（改动会让旧存档失效）
define config.save_directory = "OtherworldEntwined-1"

define config.window_icon = "gui/window_icon.png"

## 打包配置
init python:
    build.classify('**~', None)
    build.classify('**.bak', None)
    build.classify('**/.**', None)
    build.classify('**/#**', None)
    build.classify('**/thumbs.db', None)

    build.documentation('*.html')
    build.documentation('*.txt')
