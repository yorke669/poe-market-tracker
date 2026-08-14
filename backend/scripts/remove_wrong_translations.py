#!/usr/bin/env python3
"""删除 name_cn.json 中的错误词缀翻译"""

import json
from pathlib import Path

# 需要删除的错误翻译（词缀被错误翻译成物品名称）
WRONG_TRANSLATIONS = [
    "6% increased Mana Reservation Efficiency of Skills",
    "12% increased Damage with Two Handed Weapons",
    "Minions deal 10% increased Damage",
    "12% increased Chaos Damage",
    "12% increased Fire Damage",
    "12% increased Chaos Damage over Time",
    "12% increased Physical Damage",
    "12% increased Cold Damage",
    "12% increased Damage with Bows, 12% increased Damage Over Time with Bow Skills",
    "12% increased Lightning Damage",
    "10% increased Spell Damage",
    "Staff Attacks deal 12% increased Damage with Hits and Ailments, Mace or Sceptre Attacks deal 12% increased Damage with Hits and Ailments",
    "12% increased Trap Damage, 12% increased Mine Damage",
    "12% increased Attack Damage while holding a Shield",
    "Wand Attacks deal 12% increased Damage with Hits and Ailments",
    "10% increased Life Recovery from Flasks, 10% increased Mana Recovery from Flasks",
    "10% increased Damage while affected by a Herald",
    "Axe Attacks deal 12% increased Damage with Hits and Ailments, Sword Attacks deal 12% increased Damage with Hits and Ailments",
    "10% increased Area Damage",
    "10% increased Elemental Damage",
    "15% increased Critical Strike Chance",
    "6% increased maximum Mana",
    "6% increased Flask Effect Duration",
    "Minions have 12% increased maximum Life",
    "12% increased Attack Damage while Dual Wielding",
    "10% increased Projectile Damage",
    "12% increased Totem Damage",
    "12% increased Physical Damage over Time",
    "15% increased Armour",
    "10% increased Attack Damage",
    "Claw Attacks deal 12% increased Damage with Hits and Ailments, Dagger Attacks deal 12% increased Damage with Hits and Ailments",
    "12% increased Burning Damage",
    "+2% Chance to Block Attack Damage",
    "6% increased maximum Energy Shield",
    "Exerted Attacks deal 20% increased Damage",
    "+12% to Chaos Resistance",
    "Channelling Skills deal 12% increased Damage",
    "Minions deal 10% increased Damage while you are affected by a Herald",
    "12% increased Brand Damage",
    "+4% chance to Suppress Spell Damage",
    "4% increased maximum Life",
    "2% Chance to Block Spell Damage",
    "+15% to Cold Resistance",
    "+15% to Fire Resistance",
    "15% increased Evasion Rating",
    "+15% to Lightning Resistance",
    "2% increased Effect of your Curses",
    "10% increased Damage over Time",
    "12% increased Cold Damage over Time",
    "10% increased Effect of Non-Damaging Ailments",
]


def main():
    name_file = Path(__file__).parent.parent / "config" / "item_data_cn" / "name_cn.json"
    
    with open(name_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    print("=" * 80)
    print("删除 name_cn.json 中的错误词缀翻译")
    print("=" * 80)
    
    removed_count = 0
    for key in WRONG_TRANSLATIONS:
        if key in data:
            del data[key]
            removed_count += 1
            print(f"✓ 删除: {key}")
    
    # 写回文件
    with open(name_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print("\n" + "=" * 80)
    print(f"删除完成！共删除 {removed_count} 条错误翻译")
    print("=" * 80)
    print("\n说明：这些是星团珠宝词缀，不应该翻译成物品名称")
    print("如需词缀翻译，应创建专门的 affix_cn.json 文件")


if __name__ == "__main__":
    main()