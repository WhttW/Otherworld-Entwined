# characters/chief/character.rpy —— 村长 奥兰（主线任务委托人）
#
# 只有数据：立绘、名字、站在哪儿、点开走哪个剧本。
# 剧本本体在同目录的 dialogue.rpy 里，任务逻辑仍由 scripts/10_quests.rpy 统一管理。

define chief = Character("村长 奥兰", color="#e8c48a")


init -90 python:

    register_character(dict(
        id="chief",
        name="村长 奥兰",
        short="村长",
        title="落叶村村长",
        role="npc",
        color="#e8c48a",
        speaker="chief",
        assets=dict(portrait="char_village_chief.png"),
        village=dict(
            label="npc_chief",
            places=[dict(loc="square", x=0.68, act="chief")],
        ),
    ))
