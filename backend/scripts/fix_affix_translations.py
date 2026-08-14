#!/usr/bin/env python3
"""修复 name_cn.json 中的词缀翻译"""

import json
from pathlib import Path

# 正确的词缀翻译
AFFIX_TRANSLATIONS = {
    "6% increased Mana Reservation Efficiency of Skills": "技能的魔力保留效能提高 6%",
    "12% increased Damage with Two Handed Weapons": "双手武器伤害提高 12%",
    "Minions deal 10% increased Damage": "召唤生物伤害提高 10%",
    "12% increased Chaos Damage": "混沌伤害提高 12%",
    "12% increased Fire Damage": "火焰伤害提高 12%",
    "12% increased Chaos Damage over Time": "混沌持续伤害提高 12%",
    "12% increased Physical Damage": "物理伤害提高 12%",
    "12% increased Cold Damage": "冰霜伤害提高 12%",
    "12% increased Damage with Bows, 12% increased Damage Over Time with Bow Skills": "弓伤害提高 12%，弓技能持续伤害提高 12%",
    "12% increased Lightning Damage": "闪电伤害提高 12%",
    "10% increased Spell Damage": "法术伤害提高 10%",
    "Staff Attacks deal 12% increased Damage with Hits and Ailments, Mace or Sceptre Attacks deal 12% increased Damage with Hits and Ailments": "长杖攻击击中和异常状态伤害提高 12%，锤或短杖攻击击中和异常状态伤害提高 12%",
    "12% increased Trap Damage, 12% increased Mine Damage": "陷阱伤害提高 12%，地雷伤害提高 12%",
    "12% increased Attack Damage while holding a Shield": "持盾时攻击伤害提高 12%",
    "Wand Attacks deal 12% increased Damage with Hits and Ailments": "法杖攻击击中和异常状态伤害提高 12%",
    "10% increased Life Recovery from Flasks, 10% increased Mana Recovery from Flasks": "药剂生命回复提高 10%，药剂魔力回复提高 10%",
    "10% increased Damage while affected by a Herald": "受捷影响时伤害提高 10%",
    "Axe Attacks deal 12% increased Damage with Hits and Ailments, Sword Attacks deal 12% increased Damage with Hits and Ailments": "斧攻击击中和异常状态伤害提高 12%，剑攻击击中和异常状态伤害提高 12%",
    "10% increased Area Damage": "范围伤害提高 10%",
    "10% increased Elemental Damage": "元素伤害提高 10%",
    "15% increased Critical Strike Chance": "暴击率提高 15%",
    "6% increased maximum Mana": "最大魔力提高 6%",
    "6% increased Flask Effect Duration": "药剂效果持续时间延长 6%",
    "Minions have 12% increased maximum Life": "召唤生物最大生命提高 12%",
    "12% increased Attack Damage while Dual Wielding": "双持时攻击伤害提高 12%",
    "10% increased Projectile Damage": "投射物伤害提高 10%",
    "12% increased Totem Damage": "图腾伤害提高 12%",
    "12% increased Physical Damage over Time": "物理持续伤害提高 12%",
    "15% increased Armour": "护甲提高 15%",
    "10% increased Attack Damage": "攻击伤害提高 10%",
    "Claw Attacks deal 12% increased Damage with Hits and Ailments, Dagger Attacks deal 12% increased Damage with Hits and Ailments": "爪攻击击中和异常状态伤害提高 12%，匕首攻击击中和异常状态伤害提高 12%",
    "12% increased Burning Damage": "燃烧伤害提高 12%",
    "+2% Chance to Block Attack Damage": "+2% 攻击伤害格挡几率",
    "6% increased maximum Energy Shield": "最大能量护盾提高 6%",
    "Exerted Attacks deal 20% increased Damage": "发力攻击伤害提高 20%",
    "+12% to Chaos Resistance": "+12% 混沌抗性",
    "Channelling Skills deal 12% increased Damage": "引导技能伤害提高 12%",
    "Minions deal 10% increased Damage while you are affected by a Herald": "受捷影响时召唤生物伤害提高 10%",
    "12% increased Brand Damage": "烙印伤害提高 12%",
    "+4% chance to Suppress Spell Damage": "+4% 法术伤害压制几率",
    "4% increased maximum Life": "最大生命提高 4%",
    "2% Chance to Block Spell Damage": "2% 法术伤害格挡几率",
    "+15% to Cold Resistance": "+15% 冰霜抗性",
    "+15% to Fire Resistance": "+15% 火焰抗性",
    "15% increased Evasion Rating": "闪避值提高 15%",
    "+15% to Lightning Resistance": "+15% 闪电抗性",
    "2% increased Effect of your Curses": "诅咒效果提高 2%",
    "10% increased Damage over Time": "持续伤害提高 10%",
    "12% increased Cold Damage over Time": "冰霜持续伤害提高 12%",
    "10% increased Effect of Non-Damaging Ailments": "非伤害型异常状态效果提高 10%",
}


def main():
    name_file = Path(__file__).parent.parent / "config" / "item_data_cn" / "name_cn.json"
    
    with open(name_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    print("=" * 80)
    print("修复 name_cn.json 中的词缀翻译")
    print("=" * 80)
    
    fixed_count = 0
    for key, correct_translation in AFFIX_TRANSLATIONS.items():
        if key in data:
            old_translation = data[key]
            data[key] = correct_translation
            fixed_count += 1
            print(f"✓ 修复: {key}")
            print(f"  旧: {old_translation}")
            print(f"  新: {correct_translation}")
            print()
        else:
            # 如果不存在，添加进去
            data[key] = correct_translation
            fixed_count += 1
            print(f"✓ 添加: {key}")
            print(f"  新: {correct_translation}")
            print()
    
    # 写回文件
    with open(name_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print("=" * 80)
    print(f"修复完成！共修复 {fixed_count} 条词缀翻译")
    print("=" * 80)


if __name__ == "__main__":
    main()