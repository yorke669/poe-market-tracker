"""物品类型内置常量（PoE 1 poe.ninja 全类型，见 doc/item_data_model.md 第 2/5 节）。

每个元素为 (item_type_en, item_type_cn, category)：
- item_type_en：poe.ninja type（国际服查询 key）
- item_type_cn：中文展示名
- category：currency（货币类）/ item（仓库物品类）
"""

# (item_type_en, item_type_cn, category)
ITEM_TYPE_OPTIONS: list[tuple[str, str, str]] = [
    # 货币类（currency/overview，仅 chaosEquivalent）
    ("Currency", "通货", "currency"),
    ("Fragment", "碎片", "currency"),
    ("Runegraft", "符文雕刻", "currency"),
    ("AllflameEmber", "万焰余烬", "currency"),
    ("Tattoo", "纹身", "currency"),
    ("Omen", "预兆", "currency"),
    ("DjinnCoin", "神灯硬币", "currency"),
    ("Ducat", "杜卡特", "currency"),
    ("EnshroudingCrystal", "覆裹水晶", "currency"),
    ("DivinationCard", "命运卡", "currency"),
    ("Artifact", "遗物", "currency"),
    ("Oil", "油", "currency"),
    ("DeliriumOrb", "谵妄宝珠", "currency"),
    ("Scarab", "圣甲虫", "currency"),
    ("Astrolabe", "星盘", "currency"),
    ("Fossil", "化石", "currency"),
    ("Resonator", "共振器", "currency"),
    ("Essence", "精髓", "currency"),
    # 仓库物品类（item/overview，chaosValue + divineValue）
    ("Wombgift", "子宫赠礼", "item"),
    ("Incubator", "孵化器", "item"),
    ("UniqueWeapon", "传奇武器", "item"),
    ("UniqueArmour", "传奇护甲", "item"),
    ("UniqueAccessory", "传奇饰品", "item"),
    ("UniqueFlask", "传奇药剂", "item"),
    ("UniqueJewel", "传奇珠宝", "item"),
    ("ForbiddenJewel", "禁忌珠宝", "item"),
    ("ShrineBelt", "圣坛腰带", "item"),
    ("UniqueTincture", "传奇酊剂", "item"),
    ("UniqueRelic", "传奇圣物", "item"),
    ("SkillGem", "技能宝石", "item"),
    ("ImbuedGem", "灌注宝石", "item"),
    ("ClusterJewel", "集群珠宝", "item"),
    ("Map", "地图", "item"),
    ("BlightedMap", "枯萎地图", "item"),
    ("BlightRavagedMap", "枯萎蹂躏地图", "item"),
    ("UniqueMap", "传奇地图", "item"),
    ("ValdoMap", "瓦尔多地图", "item"),
    ("Invitation", "邀请函", "item"),
    ("Memory", "记忆", "item"),
    ("IncursionTemple", "神庙", "item"),
    ("BaseType", "基底类型", "item"),
    ("Flask", "药剂", "item"),
    ("Beast", "野兽", "item"),
    ("Vial", "小瓶", "item"),
]


# 类型图标（emoji 兜底，前端没图也能展示；后续可换 poe.ninja 真实图标）
_ITEM_TYPE_ICONS: dict[str, str] = {
    "Currency": "🪙", "Fragment": "🧩", "Runegraft": "🪄", "AllflameEmber": "🔥",
    "Tattoo": "🖋️", "Omen": "🔮", "DjinnCoin": "🪔", "Ducat": "🪙",
    "EnshroudingCrystal": "💠", "DivinationCard": "🃏", "Artifact": "⚱️", "Oil": "🧴",
    "DeliriumOrb": "🌀", "Scarab": "🪲", "Astrolabe": "🔆", "Fossil": "🦴",
    "Resonator": "🔱", "Essence": "💧",
    "Wombgift": "🫀", "Incubator": "🥚",
    "UniqueWeapon": "⚔️", "UniqueArmour": "🛡️", "UniqueAccessory": "💍",
    "UniqueFlask": "🍶", "UniqueJewel": "💎", "ForbiddenJewel": "💠",
    "ShrineBelt": "🎗️", "UniqueTincture": "🧪", "UniqueRelic": "🏺",
    "SkillGem": "🔷", "ImbuedGem": "🔹", "ClusterJewel": "🔸",
    "Map": "🗺️", "BlightedMap": "🟢", "BlightRavagedMap": "☣️", "UniqueMap": "🟣",
    "ValdoMap": "🔶", "Invitation": "✉️", "Memory": "🧠", "IncursionTemple": "🏛️",
    "BaseType": "🧱", "Flask": "🏺", "Beast": "🐾", "Vial": "💉",
}


# Ninja 风格的左侧分类分组：组名 + 排序后的 item_type_en 列表
# 顺序对应 poe.ninja economy 页面侧栏：GENERAL → EQUIPMENT & GEMS → ATLAS → CRAFTING
ITEM_TYPE_GROUPS: list[tuple[str, list[str]]] = [
    ("GENERAL", [
        "Currency", "Fragment", "Wombgift", "Runegraft", "AllflameEmber",
        "Tattoo", "Omen", "DjinnCoin", "Ducat", "EnshroudingCrystal",
        "DivinationCard", "Artifact", "Oil", "Incubator",
    ]),
    ("EQUIPMENT & GEMS", [
        "UniqueWeapon", "UniqueArmour", "UniqueAccessory", "UniqueFlask",
        "UniqueJewel", "ForbiddenJewel", "ShrineBelt", "UniqueTincture",
        "UniqueRelic", "SkillGem", "ImbuedGem", "ClusterJewel",
    ]),
    ("ATLAS", [
        "Map", "BlightedMap", "BlightRavagedMap", "UniqueMap", "ValdoMap",
        "DeliriumOrb", "Invitation", "Scarab", "Astrolabe", "Memory", "IncursionTemple",
    ]),
    ("CRAFTING", [
        "BaseType", "Flask", "Fossil", "Resonator", "Beast", "Essence", "Vial",
    ]),
]


def get_type_icon(item_type_en: str) -> str:
    """获取类型 emoji 图标（前端侧栏展示用）。"""
    return _ITEM_TYPE_ICONS.get(item_type_en, "📦")
