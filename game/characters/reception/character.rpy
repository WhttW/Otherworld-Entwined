# characters/nora/character.rpy —— 诺拉（杂货铺柜台，委托板）

define reception = Character("诺拉", color="#ffc98a")


init -90 python:

    register_character(dict(
        id="reception",
        name="诺拉",
        short="诺拉",
        title="杂货铺登记员",
        role="npc",
        color="#ffc98a",
        speaker="reception",
        assets=dict(portrait="char_reception.png"),
        village=dict(
            label="npc_reception",
            places=[dict(loc="shop", x=0.70, act="reception")],
        ),
    ))
