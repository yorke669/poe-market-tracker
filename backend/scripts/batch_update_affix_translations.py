#!/usr/bin/env python3
"""从国服 API 数据批量更新词缀翻译"""

import json
from pathlib import Path


def load_affix_data() -> dict:
    """加载国服 API 的词缀数据"""
    affix_file = Path(__file__).parent.parent / "config" / "item_data_cn" / "affix_cn.json"
    
    with open(affix_file, 'r', encoding='utf-8') as f:
        return json.load(f)


def find_correct_translations(affix_data: dict) -> dict:
    """从国服 API 数据中查找正确的词缀翻译"""
    
    # 手动映射：英文原文 → 中文关键词（用于搜索）
    search_keywords = {
        "6% increased Mana Reservation Efficiency of Skills": "技能的魔力保留效能提高",
        "12% increased Damage with Two Handed Weapons": "双手武器伤害提高",
        "Minions deal 10% increased Damage": "召唤生物伤害提高",
        "12% increased Chaos Damage": "混沌伤害提高",
        "12% increased Fire Damage": "火焰伤害提高",
        "12% increased Chaos Damage over Time": "混沌持续伤害提高",
        "12% increased Physical Damage": "物理伤害提高",
        "12% increased Cold Damage": "冰霜伤害提高",
        "12% increased Damage with Bows, 12% increased Damage Over Time with Bow Skills": "弓伤害提高",
        "12% increased Lightning Damage": "闪电伤害提高",
        "10% increased Spell Damage": "法术伤害提高",
        "Staff Attacks deal 12% increased Damage with Hits and Ailments, Mace or Sceptre Attacks deal 12% increased Damage with Hits and Ailments": "长杖攻击击中",
        "12% increased Trap Damage, 12% increased Mine Damage": "陷阱伤害提高",
        "12% increased Attack Damage while holding a Shield": "持盾时攻击伤害提高",
        "Wand Attacks deal 12% increased Damage with Hits and Ailments": "法杖攻击击中",
        "10% increased Life Recovery from Flasks, 10% increased Mana Recovery from Flasks": "药剂生命回复提高",
        "10% increased Damage while affected by a Herald": "受捷影响时，伤害提高",
        "Axe Attacks deal 12% increased Damage with Hits and Ailments, Sword Attacks deal 12% increased Damage with Hits and Ailments": "斧攻击击中",
        "10% increased Area Damage": "范围伤害提高",
        "10% increased Elemental Damage": "元素伤害提高",
        "15% increased Critical Strike Chance": "暴击率提高",
        "6% increased maximum Mana": "最大魔力提高",
        "6% increased Flask Effect Duration": "药剂效果持续时间延长",
        "Minions have 12% increased maximum Life": "召唤生物最大生命提高",
        "12% increased Attack Damage while Dual Wielding": "双持时攻击伤害提高",
        "10% increased Projectile Damage": "投射物伤害提高",
        "12% increased Totem Damage": "图腾伤害提高",
        "12% increased Physical Damage over Time": "物理持续伤害提高",
        "15% increased Armour": "护甲提高",
        "10% increased Attack Damage": "攻击伤害提高",
        "Claw Attacks deal 12% increased Damage with Hits and Ailments, Dagger Attacks deal 12% increased Damage with Hits and Ailments": "爪攻击击中",
        "12% increased Burning Damage": "燃烧伤害提高",
        "+2% Chance to Block Attack Damage": "攻击伤害格挡几率",
        "6% increased maximum Energy Shield": "最大能量护盾提高",
        "Exerted Attacks deal 20% increased Damage": "发力攻击伤害提高",
        "+12% to Chaos Resistance": "混沌抗性",
        "Channelling Skills deal 12% increased Damage": "引导技能伤害提高",
        "Minions deal 10% increased Damage while you are affected by a Herald": "你受捷影响时，召唤生物的伤害提高",
        "12% increased Brand Damage": "烙印伤害提高",
        "+4% chance to Suppress Spell Damage": "法术伤害压制几率",
        "4% increased maximum Life": "最大生命提高",
        "2% Chance to Block Spell Damage": "法术伤害格挡几率",
        "+15% to Cold Resistance": "冰霜抗性",
        "+15% to Fire Resistance": "火焰抗性",
        "15% increased Evasion Rating": "闪避值提高",
        "+15% to Lightning Resistance": "闪电抗性",
        "2% increased Effect of your Curses": "诅咒效果提高",
        "10% increased Damage over Time": "持续伤害提高",
        "12% increased Cold Damage over Time": "冰霜持续伤害提高",
        "10% increased Effect of Non-Damaging Ailments": "非伤害型异常状态效果提高",
    }
    
    correct_translations = {}
    
    # 遍历每个需要查找的词缀
    for en_text, keyword in search_keywords.items():
        # 在国服 API 数据中搜索包含关键词的词缀
        for affix_id, cn_text in affix_data.items():
            if keyword in cn_text:
                # 找到匹配的词缀，提取数值并替换
                # 如果是 enchant 类型，可能已经包含具体数值
                if "enchant" in affix_id:
                    # 直接使用（已经包含数值）
                    correct_translations[en_text] = cn_text
                    break
                else:
                    # 需要替换 # 为具体数值
                    # 从英文原文中提取数值
                    import re
                    numbers = re.findall(r'\d+', en_text)
                    if numbers:
                        # 替换所有 # 为具体数值
                        result = cn_text
                        for num in numbers:
                            result = result.replace('#', num, 1)
                        correct_translations[en_text] = result
                        break
    
    return correct_translations


def update_name_cn(correct_translations: dict):
    """更新 name_cn.json"""
    name_file = Path(__file__).parent.parent / "config" / "item_data_cn" / "name_cn.json"
    
    with open(name_file, 'r', encoding='utf-8') as f:
        name_data = json.load(f)
    
    # 更新翻译
    updated_count = 0
    for key, correct_translation in correct_translations.items():
        if key in name_data:
            old_translation = name_data[key]
            name_data[key] = correct_translation
            updated_count += 1
            print(f"✓ 更新: {key}")
            print(f"  旧: {old_translation}")
            print(f"  新: {correct_translation}")
            print()
    
    # 写回文件
    with open(name_file, 'w', encoding='utf-8') as f:
        json.dump(name_data, f, ensure_ascii=False, indent=2)
    
    print(f"共更新 {updated_count} 条翻译")


def main():
    print("=" * 80)
    print("从国服 API 数据批量更新词缀翻译")
    print("=" * 80)
    print()
    
    # 加载国服 API 数据
    print("加载国服 API 词缀数据...")
    affix_data = load_affix_data()
    print(f"✓ 加载完成，共 {len(affix_data)} 条词缀")
    print()
    
    # 查找正确翻译
    print("查找正确翻译...")
    correct_translations = find_correct_translations(affix_data)
    print(f"✓ 找到 {len(correct_translations)} 条匹配的翻译")
    print()
    
    # 更新 name_cn.json
    print("更新 name_cn.json...")
    update_name_cn(correct_translations)
    
    print("\n" + "=" * 80)
    print("完成！")
    print("=" * 80)


if __name__ == "__main__":
    main()