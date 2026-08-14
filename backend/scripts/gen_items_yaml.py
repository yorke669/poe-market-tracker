"""
从 poe.ninja API 获取 Allflame 联盟的所有通货(Currency)和碎片(Fragment)数据，
整理成 items 表格式的 YAML 文件，用于批量入库。

用法: cd backend && uv run python scripts/gen_items_yaml.py
"""

import json
import hashlib
import urllib.request
import yaml
from datetime import datetime, timezone

LEAGUE = "Allflame"
BASE = "https://poe.ninja/poe1/api/economy"

# 中文名映射（常用通货/碎片）
NAME_CN = {
    # Currency
    "Chaos Orb": "混沌石",
    "Exalted Orb": "崇高石",
    "Divine Orb": "神圣石",
    "Mirror of Kalandra": "卡兰德拉魔镜",
    "Hinekora's Lock": "辛科拉锁",
    "Broken Mirror of Kalandra": "破碎卡兰德拉魔镜",
    "Orb of Dominance": "统御石",
    "Awakener's Orb": "觉醒石",
    "Fracturing Orb": "裂变石",
    "Tailoring Orb": "裁缝石",
    "Tempering Orb": "回火石",
    "Reflecting Mist": "反射迷雾",
    "Orb of Conflict": "冲突石",
    "Exceptional Eldritch Ember": "卓越异界余烬",
    "Orb of Remembrance": "回忆石",
    "Veiled Chaos Orb": "遮蔽混沌石",
    "Sacred Orb": "神圣 orb",
    "Eldritch Orb of Annulment": "异界 annihilate 石",
    "Orb of Intention": "意图石",
    "Eldritch Chaos Orb": "异界混沌石",
    "Prismatic Catalyst": "棱镜催化剂",
    "Ritual Vessel": "仪式容器",
    "Ancient Orb": "远古石",
    "Tainted Catalyst": "污秽催化剂",
    "Unstable Catalyst": "不稳定催化剂",
    "Grand Eldritch Ember": "大型异界余烬",
    "Orb of Annulment": "annihilate 石",
    "Turbulent Catalyst": "狂暴催化剂",
    "Chromatic Orb": "染色石",
    "Imbued Catalyst": "灌注催化剂",
    "Abrasive Catalyst": "研磨催化剂",
    "Tempering Catalyst": "回火催化剂",
    "Fertile Catalyst": "富饶催化剂",
    "Accelerating Catalyst": "加速催化剂",
    "Scrying Orb": "预言石",
    "Dead Man's Sulphur": "死者硫磺",
    "Noxious Catalyst": "剧毒催化剂",
    "Gemcutter's Prism": "宝石匠棱镜",
    "Intrinsic Catalyst": "本质催化剂",
    "Tainted Armourer's Scrap": "污秽护甲碎片",
    "Grand Eldritch Ichor": "大型异界灵液",
    "Tainted Chromatic Orb": "污秽染色石",
    "Enkindling Orb": "点燃石",
    "Glassblower's Bauble": "玻璃匠的宝珠",
    "Stacked Deck": "一叠命运卡",
    "Regal Orb": "皇家石",
    "Vaal Orb": "瓦尔石",
    "Orb of Regret": "后悔石",
    "Orb of Scouring": "磨金石",
    "Blessed Orb": "祝福石",
    "Orb of Transmutation": "蜕变石",
    "Scroll of Wisdom": "智慧卷轴",
    "Orb of Binding": "绑定石",
    "Orb of Unmaking": "毁灭石",
    "Instilling Orb": "灌注石",
    "Greater Eldritch Ember": "大型异界余烬",
    "Lesser Eldritch Ichor": "小型异界灵液",
    "Greater Eldritch Ichor": "大型异界灵液",
    "Lesser Eldritch Ember": "小型异界余烬",
    "Orb of Alteration": "改造石",
    "Orb of Alchemy": "点金石",
    "Armourer's Scrap": "护甲碎片",
    "Orb of Fusing": "融合石",
    "Orb of Augmentation": "增幅石",
    "Orb of Chance": "机会石",
    "Blacksmith's Whetstone": "铁匠磨刀石",
    "Jeweller's Orb": "珠宝匠石",
    "Vivid Crystallised Lifeforce": "鲜活结晶生命力",
    "Portal Scroll": "传送卷轴",
    "Primal Crystallised Lifeforce": "原始结晶生命力",
    "Wild Crystallised Lifeforce": "狂野结晶生命力",
    # Fragment
    "Syndicate Medallion": "密教勋章",
    "Shiny Reliquary Key": "闪亮遗物钥匙",
    "Traumatic Reliquary Key": "创伤遗物钥匙",
    "Oubliette Reliquary Key": "遗忘遗物钥匙",
    "Valdo's Puzzle Box": "瓦尔多谜题盒",
    "Forgotten Reliquary Key": "被遗忘的遗物钥匙",
    "Decaying Reliquary Key": "腐朽遗物钥匙",
    "Zorath's Eye of the Inevitable": "佐拉斯的必然之眼",
    "Devouring Fragment": "吞噬碎片",
    "Echo of Loneliness": "孤独回声",
    "Lonely Reliquary Key": "孤独遗物钥匙",
    "Echo of Trauma": "创伤回声",
    "Sacred Blossom": "神圣之花",
    "An Audience With The King": "觐见国王",
    "Cosmic Fragment": "宇宙碎片",
    "Echo of Reverence": "崇敬回声",
    "Timeless Maraketh Emblem": "永恒马拉凯徽章",
    "Blazing Fragment": "炽燃碎片",
    "Reverent Fragment": "虔诚碎片",
    "Message in a Bottle": "瓶中消息",
    "Gift to the Goddess": "献给女神的礼物",
    "Decaying Fragment": "腐朽碎片",
    "Dedication to the Goddess": "献给女神的奉献",
    "Timeless Templar Emblem": "永恒圣殿徽章",
    "Timeless Vaal Emblem": "永恒瓦尔徽章",
    "Drox's Crest": "德罗克斯的纹章",
    "Mortal Ignorance": "凡人无知",
    "Mortal Hope": "凡人希望",
    "Fragment of the Hydra": "九头蛇碎片",
    "Fragment of the Minotaur": "牛头人碎片",
    "Timeless Karui Emblem": "永恒卡鲁伊徽章",
    "Timeless Maraketh Splinter": "永恒马拉凯碎片",
    "Fragment of Enslavement": "奴役碎片",
    "Fragment of Eradication": "根除碎片",
    "Fragment of Terror": "恐惧碎片",
    "Tribute to the Goddess": "献给女神的贡品",
    "The Maven's Writ": "贤主手令",
    "Al-Hezmin's Crest": "阿尔赫兹明的纹章",
    "Baran's Crest": "巴兰的纹章",
    "Veritania's Crest": "维里塔尼亚的纹章",
    "Voidborn Reliquary Key": "虚空遗物钥匙",
    "Awakening Fragment": "觉醒碎片",
    "Synthesising Fragment": "合成碎片",
    "Reality Fragment": "现实碎片",
    "Traumatic Fragment": "创伤碎片",
    "Lonely Fragment": "孤独碎片",
    "Zorath's Eye of Malevolence": "佐拉斯的恶意之眼",
    "Zorath's Eye of Authority": "佐拉斯的权威之眼",
    "Zorath's Eye of the Endless": "佐拉斯的无尽之眼",
    "Timeless Eternal Emblem": "永恒帝国徽章",
    "Fragment of Purification": "净化碎片",
    "Fragment of the Phoenix": "凤凰碎片",
    "Fragment of Constriction": "紧缩碎片",
    "Mortal Rage": "凡人愤怒",
    "Hivebrain Gland": "脑巢腺体",
    "Fragment of the Chimera": "奇美拉碎片",
    "Simulacrum": "幻像",
    "Mortal Grief": "凡人悲伤",
    "Offering to the Goddess": "献给女神的祭品",
    "Timeless Eternal Empire Splinter": "永恒帝国碎片",
    "Timeless Vaal Splinter": "永恒瓦尔碎片",
    "Fragment of Shape": "形态碎片",
    "Sacrifice at Dusk": "黄昏祭品",
    "Sacrifice at Midnight": "午夜祭品",
    "Sacrifice at Dawn": "黎明祭品",
    "Sacrifice at Noon": "正午祭品",
    "Divine Vessel": "神圣容器",
    "Timeless Karui Splinter": "永恒卡鲁伊碎片",
    "Timeless Templar Splinter": "永恒圣殿碎片",
    "Fragment of Knowledge": "知识碎片",
    "Fragment of Emptiness": "空虚碎片",
    "Simulacrum Splinter": "幻像碎片",
    "Crescent Splinter": "新月碎片",
}

# item_type 中文映射
TYPE_CN = {
    "Currency": "通货",
    "Fragment": "碎片",
}


def gen_uuid(name: str) -> str:
    return hashlib.md5(name.encode()).hexdigest()


def fetch_json(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": "POE-Items-Generator/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read())


def build_items_from_currency(lines, currency_details):
    """从 Currency overview 构建 items 列表"""
    # 构建 icon 映射
    icon_map = {}
    for d in currency_details:
        icon_map[d["name"]] = d.get("icon", "")

    items = []
    for line in lines:
        name = line["currencyTypeName"]
        details_id = line.get("detailsId", "")
        chaos_eq = line.get("chaosEquivalent", 0)
        icon = icon_map.get(name, "")

        items.append({
            "item_uuid": gen_uuid(name),
            "name_en": name,
            "name_cn": NAME_CN.get(name, ""),
            "item_type_en": "Currency",
            "item_type_cn": "通货",
            "category": "currency",
            "icon_url": icon,
            "details_id": details_id,
        })
    return items


def build_items_from_fragment(lines, currency_details):
    """从 Fragment overview 构建 items 列表"""
    icon_map = {}
    for d in currency_details:
        icon_map[d["name"]] = d.get("icon", "")

    items = []
    for line in lines:
        name = line["currencyTypeName"]
        details_id = line.get("detailsId", "")
        icon = icon_map.get(name, "")

        items.append({
            "item_uuid": gen_uuid(name),
            "name_en": name,
            "name_cn": NAME_CN.get(name, ""),
            "item_type_en": "Fragment",
            "item_type_cn": "碎片",
            "category": "currency",
            "icon_url": icon,
            "details_id": details_id,
        })
    return items


def build_items_from_itemoverview(lines, item_type_en, item_type_cn, category="item"):
    """从 item overview API 构建 items 列表"""
    items = []
    for line in lines:
        name = line["name"]
        icon = line.get("icon", "")
        details_id = line.get("detailsId", "")
        variant = line.get("variant", "")
        base_type = line.get("baseType", "")

        items.append({
            "item_uuid": gen_uuid(name + (variant or "")),
            "name_en": name,
            "name_cn": NAME_CN.get(name, ""),
            "item_type_en": item_type_en,
            "item_type_cn": item_type_cn,
            "category": category,
            "base_type": base_type if base_type else None,
            "variant": variant if variant else None,
            "icon_url": icon,
            "details_id": details_id,
        })
    return items


def main():
    print(f"=== 从 poe.ninja 获取 {LEAGUE} 联盟物品数据 ===\n")

    all_items = []

    # 1. Currency
    print("[1/7] 获取 Currency 数据...")
    currency_data = fetch_json(f"{BASE}/stash/current/currency/overview?league={LEAGUE}&type=Currency")
    currency_items = build_items_from_currency(
        currency_data["lines"],
        currency_data.get("currencyDetails", []),
    )
    print(f"  -> 获取到 {len(currency_items)} 个通货物品")
    all_items.extend(currency_items)

    # 2. Fragment
    print("[2/7] 获取 Fragment 数据...")
    fragment_data = fetch_json(f"{BASE}/stash/current/currency/overview?league={LEAGUE}&type=Fragment")
    fragment_items = build_items_from_fragment(
        fragment_data["lines"],
        fragment_data.get("currencyDetails", []),
    )
    print(f"  -> 获取到 {len(fragment_items)} 个碎片物品")
    all_items.extend(fragment_items)

    # 3-7. Unique items
    unique_types = [
        ("UniqueWeapon", "UniqueWeapon", "暗金武器"),
        ("UniqueArmour", "UniqueArmour", "暗金护甲"),
        ("UniqueAccessory", "UniqueAccessory", "暗金饰品"),
        ("UniqueJewel", "UniqueJewel", "暗金珠宝"),
        ("UniqueFlask", "UniqueFlask", "暗金药水"),
    ]
    for i, (api_type, type_en, type_cn) in enumerate(unique_types, start=3):
        print(f"[{i}/7] 获取 {type_cn} 数据...")
        try:
            data = fetch_json(f"{BASE}/stash/current/item/overview?league={LEAGUE}&type={api_type}")
            items = build_items_from_itemoverview(data["lines"], type_en, type_cn)
            print(f"  -> 获取到 {len(items)} 个{type_cn}物品")
            all_items.extend(items)
        except Exception as e:
            print(f"  -> 获取失败: {e}")

    # 去重（按 name_en + variant）
    seen = set()
    unique_items = []
    for item in all_items:
        key = item["name_en"] + (item.get("variant") or "")
        if key not in seen:
            seen.add(key)
            unique_items.append(item)

    print(f"\n=== 总计 {len(unique_items)} 个不重复物品 ===")

    # 输出 YAML
    output = {
        "meta": {
            "league": LEAGUE,
            "source": "poe.ninja",
            "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "total_items": len(unique_items),
        },
        "items": unique_items,
    }

    out_path = "config/items_allflame.yaml"
    with open(out_path, "w", encoding="utf-8") as f:
        yaml.dump(output, f, allow_unicode=True, default_flow_style=False, sort_keys=False)

    print(f"\n已写入: {out_path}")

    # 按类型统计
    type_counts = {}
    for item in unique_items:
        t = item["item_type_en"]
        type_counts[t] = type_counts.get(t, 0) + 1
    print("\n--- 按类型统计 ---")
    for t, c in sorted(type_counts.items(), key=lambda x: -x[1]):
        print(f"  {t:20s}: {c}")

    # 预览前 10 个
    print("\n--- 预览前 10 个物品 ---")
    for item in unique_items[:10]:
        print(f"  {item['name_en']:40s} | {item['name_cn']:10s} | {item['item_type_en']:20s} | uuid={item['item_uuid']}")


if __name__ == "__main__":
    main()
