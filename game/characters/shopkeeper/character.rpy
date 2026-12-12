# characters/balt/character.rpy —— 店主 巴尔特（杂货铺买卖）

define shopkeeper = Character("店主 巴尔特", color="#e8c48a")


init -90 python:

    register_character(dict(
        id="shopkeeper",
        name="店主 巴尔特",
        short="巴尔特",
        title="杂货铺店主",
        role="npc",
        color="#e8c48a",
        speaker="shopkeeper",
        assets=dict(image="char_shop_owner", portrait="char_shop_owner.png"),
        village=dict(
            label="village_shop",
            places=[dict(loc="shop", x=0.34, act="shopkeeper")],
        ),
    ))
