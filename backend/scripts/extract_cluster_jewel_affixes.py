#!/usr/bin/env python3
"""从国服 API 数据提取星团珠宝词缀的正确翻译"""

import json
from pathlib import Path


def load_affix_data() -> dict:
    """加载国服 API 的词缀数据"""
    affix_file = Path(__file__).parent.parent / "config" / "item_data_cn" / "affix_cn.json"
    
    with open(affix_file, 'r', encoding='utf-8') as f:
        return json.load(f)


def extract_cluster_jewel_affixes(affix_data: dict) -> dict:
    """提取星团珠宝词缀（enchant.stat_3948993189）"""
    
    # 星团珠宝词缀映射（从国服 API 数据中提取）
    cluster_affixes = {}
    
    for affix_id, cn_text in affix_data.items():
        if "enchant.stat_3948993189|" in affix_id:
            # 去掉"增加的小天赋获得："前缀
            if cn_text.startswith("增加的小天赋获得："):
                clean_text = cn_text.replace("增加的小天赋获得：", "")
                cluster_affixes[affix_id] = clean_text
    
    return cluster_affixes


def build_translation_mapping(cluster_affixes: dict) -> dict:
    """构建英文→中文翻译映射"""
    
    # 手动映射：英文原文 → enchant ID 后缀
    # 这些 ID 是从国服 API 数据中提取的
    mapping = {
        "6% increased Mana Reservation Efficiency of Skills": "54",
        "12% increased Damage with Two Handed Weapons": "6",
        "Minions deal 10% increased Damage": "17",
        "12% increased Chaos Damage": "16",
        "12% increased Fire Damage": "13",
        "12% increased Chaos Damage over Time": "19",  # 持续混沌伤害
        "12% increased Physical Damage": "21",  # 需要确认
        "12% increased Cold Damage": "15",  # 冰霜伤害
        "12% increased Damage with Bows, 12% increased Damage Over Time with Bow Skills": "4",  # 需要确认
        "12% increased Lightning Damage": "14",
        "10% increased Spell Damage": "3",  # 需要确认
        "Staff Attacks deal 12% increased Damage with Hits and Ailments, Mace or Sceptre Attacks deal 12% increased Damage with Hits and Ailments": "2",
        "12% increased Trap Damage, 12% increased Mine Damage": "33",
        "12% increased Attack Damage while holding a Shield": "8",
        "Wand Attacks deal 12% increased Damage with Hits and Ailments": "5",
        "10% increased Life Recovery from Flasks, 10% increased Mana Recovery from Flasks": "38",
        "10% increased Damage while affected by a Herald": "26",
        "Axe Attacks deal 12% increased Damage with Hits and Ailments, Sword Attacks deal 12% increased Damage with Hits and Ailments": "1",  # 需要确认
        "10% increased Area Damage": "31",
        "10% increased Elemental Damage": "12",  # 需要确认
        "15% increased Critical Strike Chance": "29",
        "6% increased maximum Mana": "41",
        "6% increased Flask Effect Duration": "37",
        "Minions have 12% increased maximum Life": "30",
        "12% increased Attack Damage while Dual Wielding": "7",
        "10% increased Projectile Damage": "32",
        "12% increased Totem Damage": "34",
        "12% increased Physical Damage over Time": "20",
        "15% increased Armour": "42",
        "10% increased Attack Damage": "9",
        "Claw Attacks deal 12% increased Damage with Hits and Ailments, Dagger Attacks deal 12% increased Damage with Hits and Ailments": "0",  # 需要确认
        "12% increased Burning Damage": "18",
        "+2% Chance to Block Attack Damage": "44",
        "6% increased maximum Energy Shield": "40",
        "Exerted Attacks deal 20% increased Damage": "28",
        "+12% to Chaos Resistance": "49",
        "Channelling Skills deal 12% increased Damage": "36",
        "Minions deal 10% increased Damage while you are affected by a Herald": "27",
        "12% increased Brand Damage": "35",
        "+4% chance to Suppress Spell Damage": "50",
        "4% increased maximum Life": "39",
        "2% Chance to Block Spell Damage": "45",
        "+15% to Cold Resistance": "47",
        "+15% to Fire Resistance": "46",
        "15% increased Evasion Rating": "43",
        "+15% to Lightning Resistance": "48",
        "2% increased Effect of your Curses": "55",  # 需要确认
        "10% increased Damage over Time": "22",
        "12% increased Cold Damage over Time": "23",  # 需要确认
        "10% increased Effect of Non-Damaging Ailments": "24",  # 需要确认
    }
    
    # 构建翻译映射
    translations = {}
    for en_text, suffix in mapping.items():
        affix_id = f"enchant.stat_3948993189|{suffix}"
        if affix_id in cluster_affixes:
            translations[en_text] = cluster_affixes[affix_id]
    
    return translations


def update_name_cn(translations: dict):
    """更新 name_cn.json"""
    name_file = Path(__file__).parent.parent / "config" / "item_data_cn" / "name_cn.json"
    
    with open(name_file, 'r', encoding='utf-8') as f:
        name_data = json.load(f)
    
    # 更新翻译
    updated_count = 0
    for en_text, cn_text in translations.items():
        if en_text in name_data:
            old_translation = name_data[en_text]
            name_data[en_text] = cn_text
            updated_count += 1
            print(f"✓ 更新: {en_text}")
            print(f"  旧: {old_translation}")
            print(f"  新: {cn_text}")
            print()
    
    # 写回文件
    with open(name_file, 'w', encoding='utf-8') as f:
        json.dump(name_data, f, ensure_ascii=False, indent=2)
    
    print(f"共更新 {updated_count} 条翻译")


def main():
    print("=" * 80)
    print("从国服 API 数据提取星团珠宝词缀翻译")
    print("=" * 80)
    print()
    
    # 加载数据
    affix_data = load_affix_data()
    print(f"✓ 加载国服 API 词缀数据：{len(affix_data)} 条")
    
    # 提取星团珠宝词缀
    cluster_affixes = extract_cluster_jewel_affixes(affix_data)
    print(f"✓ 提取星团珠宝词缀：{len(cluster_affixes)} 条")
    print()
    
    # 构建翻译映射
    translations = build_translation_mapping(cluster_affixes)
    print(f"✓ 构建翻译映射：{len(translations)} 条")
    print()
    
    # 更新 name_cn.json
    print("更新 name_cn.json...")
    update_name_cn(translations)
    
    print("\n" + "=" * 80)
    print("完成！")
    print("=" * 80)


if __name__ == "__main__":
    main()