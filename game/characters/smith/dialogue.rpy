# characters/glen/dialogue.rpy —— 格伦的武器强化剧本
# 价格与强化的数值在 character.rpy 里，这里只写他说什么。

label npc_smith:
    scene expression VILLAGE["gate"]["bg"]
    show char_blacksmith at npc_stand
    with dissolve

    smith "「站住。剑给我看看。」"
    smith "「卷刃了。你拿它砍石头了？」"
    $ _smith_price = "「%d 金，加 %d 颗狼牙。我给你重新开个口——攻击力 +3。」" % (smith_cost_gold(), SMITH_FANG_COST)
    smith "[_smith_price]"
    smith "「现在：攻击 [player.atk]　持有狼牙 [inventory.get('wolf_fang', 0)] 颗　金币 [player.gold]」"

    menu:
        "「打。」":
            $ smith_upgrade()
            smith "[smith_msg]"
        "「先算了。」":
            smith "「随你。卷刃的剑，砍两下就崩。」"

    hide char_blacksmith with dissolve
    return
