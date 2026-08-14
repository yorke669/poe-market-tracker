#!/usr/bin/env python3
"""从国服 API 数据精确匹配词缀翻译"""

import json
import re
from pathlib import Path


def load_affix_data() -> dict:
    """加载国服 API 的词缀数据"""
    affix_file = Path(__file__).parent.parent / "config" / "item_data_cn" / "affix_cn.json"
    
    with open(affix_file, 'r', encoding='utf-8') as f:
        return json.load(f)


def extract_simple_affix(affix_data: dict) -> dict:
    """提取简单词缀（不包含额外条件）"""
    simple_affixes = {}
    
    for affix_id, cn_text in affix_data.items():
        # 跳过包含复杂条件的词缀
        if any(keyword in cn_text for keyword in [
            "每", "当", "若", "在", "范围内", "影响你的", "增加的小天赋",
            "该装备", "持盾", "双持", "深渊珠宝", "奉献", "等级"
        ]):
            continue
        
        # 只保留简单词缀
        simple_affixes[affix_id] = cn_text
    
    return simple_affixes


def find_best_match(en_text: str, simple_affixes: dict) -> str:
    """从简单词缀中找到最佳匹配"""
    
    # 提取数值
    numbers = re.findall(r'\d+', en_text)
    
    # 定义关键词映射
    keyword_mappings = {
        "Mana Reservation Efficiency": "魔力保留效能",
        "Two Handed Weapons": "双手武器",
        "Minions deal": "召唤生物",
        "Chaos Damage": "混沌伤害",
        "Fire Damage": "火焰伤害",
        "Physical Damage": "物理伤害",
        "Cold Damage": "冰霜伤害",
        "Lightning Damage": "闪电伤害",
        "Spell Damage": "法术伤害",
        "Trap Damage": "陷阱伤害",
        "Mine Damage": "地雷伤害",
        "Totem Damage": "图腾伤害",
        "Brand Damage": "烙印伤害",
        "Burning Damage": "燃烧伤害",
        "Area Damage": "范围伤害",
        "Elemental Damage": "元素伤害",
        "Projectile Damage": "投射物伤害",
        "Attack Damage": "攻击伤害",
        "Damage over Time": "持续伤害",
        "Critical Strike Chance": "暴击率",
        "maximum Mana": "最大魔力",
        "maximum Life": "最大生命",
        "maximum Energy Shield": "最大能量护盾",
        "Armour": "护甲",
        "Evasion Rating": "闪避值",
        "Block Attack Damage": "攻击伤害格挡",
        "Block Spell Damage": "法术伤害格挡",
        "Chaos Resistance": "混沌抗性",
        "Cold Resistance": "冰霜抗性",
        "Fire Resistance": "火焰抗性",
        "Lightning Resistance": "闪电抗性",
        "Suppress Spell Damage": "法术伤害压制",
        "Effect of your Curses": "诅咒效果",
        "Effect of Non-Damaging Ailments": "非伤害型异常状态",
        "Flask Effect Duration": "药剂效果持续时间",
        "Flask Effect": "药剂效果",
        "Life Recovery from Flasks": "药剂生命回复",
        "Mana Recovery from Flasks": "药剂魔力回复",
        "Herald": "捷",
    }
    
    # 查找匹配的关键词
    matched_keywords = []
    for en_keyword, cn_keyword in keyword_mappings.items():
        if en_keyword in en_text:
            matched_keywords.append(cn_keyword)
    
    if not matched_keywords:
        return None
    
    # 在简单词缀中搜索
    for affix_id, cn_text in simple_affixes.items():
        # 检查是否包含所有关键词
        if all(keyword in cn_text for keyword in matched_keywords):
            # 检查数值是否匹配
            if numbers:
                # 替换 # 为具体数值
                result = cn_text
                for num in numbers:
                    result = result.replace('#', num, 1)
                return result
            else:
                return cn_text
    
    return None


def update_name_cn():
    """更新 name_cn.json"""
    # 加载国服 API 数据
    affix_data = load_affix_data()
    
    # 提取简单词缀
    simple_affixes = extract_simple_affix(affix_data)
    print(f"提取到 {len(simple_affixes)} 条简单词缀")
    
    # 需要翻译的词缀列表
    target_affixes = [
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
    
    # 加载 name_cn.json
    name_file = Path(__file__).parent.parent / "config" / "item_data_cn" / "name_cn.json"
    
    with open(name_file, 'r', encoding='utf-8') as f:
        name_data = json.load(f)
    
    # 更新翻译
    updated_count = 0
    for en_text in target_affixes:
        best_match = find_best_match(en_text, simple_affixes)
        
        if best_match and en_text in name_data:
            old_translation = name_data[en_text]
            name_data[en_text] = best_match
            updated_count += 1
            print(f"✓ 更新: {en_text}")
            print(f"  旧: {old_translation}")
            print(f"  新: {best_match}")
            print()
    
    # 写回文件
    with open(name_file, 'w', encoding='utf-8') as f:
        json.dump(name_data, f, ensure_ascii=False, indent=2)
    
    print(f"共更新 {updated_count} 条翻译")


def main():
    print("=" * 80)
    print("从国服 API 数据精确匹配词缀翻译")
    print("=" * 80)
    print()
    
    update_name_cn()
    
    print("\n" + "=" * 80)
    print("完成！")
    print("=" * 80)


if __name__ == "__main__":
    main()