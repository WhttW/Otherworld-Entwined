# characters/vera/character.rpy —— 薇拉（村口，采药支线）

define villager = Character("薇拉", color="#b9d98a")


init -90 python:

    register_character(dict(
        id="villager",
        name="薇拉",
        short="薇拉",
        title="村口采药的姑娘",
        role="npc",
        color="#b9d98a",
        speaker="villager",
        assets=dict(portrait="char_villager.png"),
        village=dict(
            label="npc_villager",
            places=[dict(loc="gate", x=0.70, act="villager")],
        ),
    ))
