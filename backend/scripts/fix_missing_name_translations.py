#!/usr/bin/env python3
"""修复 name_cn.json 中未翻译的条目"""

import json
import re
from pathlib import Path


def extract_short_name(full_name: str) -> str:
    """从完整物品名称中提取简短名称
    
    例如：
    "Mageblood Heavy Belt" -> "Mageblood"
    "Headhunter Leather Belt" -> "Headhunter"
    """
    # 常见的基础类型列表（需要移除的部分）
    base_types = [
        # 腰带
        "Heavy Belt", "Leather Belt", "Chain Belt", "Rustic Sash", "Cloth Belt",
        "Stygian Vise", "Crystal Belt", "Vanguard Belt", "Simplex Sash",
        # 戒指
        "Amethyst Ring", "Coral Ring", "Iron Ring", "Paua Ring", "Gold Ring",
        "Topaz Ring", "Sapphire Ring", "Ruby Ring", "Diamond Ring", "Moonstone Ring",
        "Two-Stone Ring", "Prismatic Ring", "Unset Ring", "Opal Ring", "Steel Ring",
        "Cerulean Ring", "Vermillion Ring", "Breach Ring",
        # 项链
        "Coral Amulet", "Paua Amulet", "Amber Amulet", "Jade Amulet", "Lapis Amulet",
        "Gold Amulet", "Onyx Amulet", "Turquoise Amulet", "Agate Amulet",
        "Citrine Amulet", "Marble Amulet", "Ashscale Talisman", "Avian Talisman",
        "Black Maw Talisman", "Bonespire Talisman", "Clutching Talisman",
        "Deadhand Talisman", "Deep Talisman", "Endless Talisman", "Fang Talisman",
        "Hexfinger Talisman", "Mandible Talisman", "Megalithic Talisman",
        "Rotfeather Talisman", "Skull Talisman", "Spine Talisman", "Stone Talisman",
        "Three Rat Talisman", "Totemic Talisman", "Tribal Talisman", "Undead Talisman",
        "Whispering Talisman",
        # 头盔
        "Iron Mask", "Plated Helmet", "Soldier Helmet", "Sallet Helmet",
        "Ezomyte Burgonet", "Nightmare Bascinet", "Royal Burgonet", "Eternal Burgonet",
        "Hubris Circlet", "Vaal Mask", "Sinner Tricorne", "Lion Pelt",
        "Silken Hood", "Leather Cap", "Ursine Pelt", "Wolf Pelt", "Falconer Helm",
        "Plague Mask", "Iron Helm", "Cone Helmet", "Gladiator Helmet",
        "Reaver Helmet", "Tricorne", "Hunter Hood", "Ursine Hood",
        # 躯干
        "Simple Robe", "Silk Robe", "Scholar Robe", "Savant's Robe",
        "Vaal Regalia", "Sacrificial Garb", "Widowsilk Robe", "Vestment of the Light",
        "Carnal Armour", "Assassin's Garb", "Destiny Leather", "Vampire Shell",
        "Sun Leather", "Nightmare Leather", "Full Leather", "Eelskin Armour",
        "Full Scale Armour", "Soldier's Brigandine", "Field Lamellar",
        "Knight's Brigandine", "Full Lamellar", "Elegant Ringmail",
        "Coruscating Ringmail", "Chainmail", "Full Chainmail", "Ringmail",
        "Scale Mail", "Full Scale Mail", "Plate Vest", "Copper Plate",
        "Titanic Plate", "Glorious Plate", "Colosseum Plate", "Astral Plate",
        "Golden Plate", "Crusader Plate", "Gore Footwear", "Slink Boots",
        "Rawhide Boots", "Goathide Boots", "Deerskin Boots", "Nubuck Boots",
        "Eelskin Boots", "Sharkskin Boots", "Shagreen Boots", "Stealth Boots",
        # 鞋子
        "Iron Greaves", "Steel Greaves", "Plated Greaves", "Antique Greaves",
        "Slink Boots", "Rawhide Boots", "Goathide Boots", "Deerskin Boots",
        "Nubuck Boots", "Eelskin Boots", "Sharkskin Boots", "Shagreen Boots",
        "Stealth Boots", "Copper Boots", "Iron Boots", "Steel Boots",
        "Plated Boots", "Antique Boots", "Two-Toned Boots", "Titan Greaves",
        "Hydrascale Boots", "Dragonscale Boots", "Vaal Greaves",
        # 手套
        "Iron Gauntlets", "Plated Gauntlets", "Steel Gauntlets", "Antique Gauntlets",
        "Rawhide Gloves", "Goathide Gloves", "Deerskin Gloves", "Nubuck Gloves",
        "Eelskin Gloves", "Sharkskin Gloves", "Shagreen Gloves", "Stealth Gloves",
        "Copper Gloves", "Iron Gloves", "Steel Gloves", "Plated Gloves",
        "Antique Gloves", "Two-Toned Gloves", "Titan Gauntlets",
        "Hydrascale Gauntlets", "Dragonscale Gauntlets", "Vaal Gauntlets",
        # 武器
        "Gnarled Branch", "Driftwood Club", "Petrified Club", "Woodful Staff",
        "Quarterstaff", "Cedar Staff", "Ezomyte Staff", "Lathi", "Cane",
        "Imperial Staff", "Eclipse Staff", "Opulent Staff", "Foul Staff",
        "Copper Sword", "Sabre", "Broad Sword", "War Sword", "Ancient Sword",
        "Ezomyte Blade", "Vaal Greatsword", "Lion Sword", "Infernal Sword",
        "Exquisite Blade", "Corroded Blade", "Serrated Sword", "Highland Blade",
        "Tiger Sword", "Ornate Sword", "Gemstone Sword", "Dragon Sword",
        "Copper Axe", "Jade Axe", "Vaal Axe", "Despot Axe", "Vaal Hatchet",
        "Ezomyte Axe", "Infernal Axe", "Woodsplitter", "Jasper Axe",
        "Copper Hammer", "Gavel", "Pernarch", "Meatgrinder", "Fright Claw",
        "Gouger", "Awl", "Nailed Fist", "Goblin Claw", "Tiger's Paw",
        "Vaal Claw", "Great Panther", "Imperial Claw", "Eagle Claw",
        "Blinder", "Stiletto", "Flaying Knife", "Butcher Knife",
        "Skean", "Poignard", "Boot Blade", "Copper Knife", "Platinum Sceptre",
        "Gold Sceptre", "Karui Sceptre", "Vaal Sceptre", "Opal Sceptre",
        "Ambush Leaguestaff", "Battle Leaguestaff", "War Leaguestaff",
        # 盾牌
        "Corroded Tower Shield", "Buckler", "Rawhide Tower Shield",
        "Gilded Tower Shield", "Ezomyte Tower Shield", "Vaal Buckler",
        "Lacquered Buckler", "Golden Buckler", "Supreme Spiked Shield",
        "Dragonbone Shield", "Vaal Spirit Shield", "Fossilised Spirit Shield",
        "Harmonic Spirit Shield", "Titanium Spirit Shield", "Thorium Spirit Shield",
        # 弓
        "Crude Bow", "Driftwood Bow", "Long Bow", "Composite Bow",
        "Recurve Bow", "Decurve Bow", "Thicket Bow", "Imperial Bow",
        "Harbinger Bow", "Ranger Bow", "Assassin Bow", "Citadel Bow",
        "Steelwood Bow", "Spine Bow", "Maraketh Bow", "Rothreach Bow",
        # 法杖
        "Sage Wand", "Serpent Wand", "Omen Wand", "Carved Wand",
        "Quartz Wand", "Spiraled Wand", "Convoking Wand", "Profane Wand",
        "Grim Wand", "Hallowed Wand", "Opal Wand", "Tornado Wand",
        # 箭袋
        "Serrated Arrow Quiver", "Sharktooth Arrow Quiver",
        "Broadhead Arrow Quiver", "Penetrating Arrow Quiver",
        "Spikepoint Arrow Quiver", "Fire Arrow Quiver", "Heavy Arrow Quiver",
        # 珠宝
        "Cobalt Jewel", "Viridian Jewel", "Crimson Jewel", "Prismatic Jewel",
        "Timeless Jewel", "Large Cluster Jewel", "Medium Cluster Jewel",
        "Small Cluster Jewel", "Megalomaniac", "Brutal Restraint",
        "Elegant Hubris", "Glorious Vanity", "Lethal Pride", "Militant Faith",
        "Small Passive Skill Amulet", "Medium Passive Skill Amulet",
        "Grand Spectrum", "Split Personality", "Thread of Hope",
        "Warlord's Reach", "Ancestral Guidance",
        # 其他
        "Fishing Rod", "Flask", "Utility Flask", "Critical Utility Flask",
    ]
    
    # 按长度降序排序，优先匹配长的
    base_types_sorted = sorted(base_types, key=len, reverse=True)
    
    for base_type in base_types_sorted:
        if full_name.endswith(base_type):
            # 提取简短名称（去掉基础类型和前面的空格）
            short_name = full_name[:-len(base_type)].strip()
            if short_name:
                return short_name
    
    # 如果没有匹配到基础类型，返回原名称
    return full_name


def main():
    """主函数"""
    
    # 文件路径
    name_cn_path = Path("/Users/xingyuke/Windows/code/ai/POE/backend/config/item_data_cn/name_cn.json")
    poe_trade_item_path = Path("/Users/xingyuke/Windows/code/ai/POE/POE Trade zh - cxy3.28.260314/json/item.json")
    
    # 读取 name_cn.json
    print("读取 name_cn.json...")
    with open(name_cn_path, "r", encoding="utf-8") as f:
        name_cn = json.load(f)
    
    # 读取 POE Trade zh 的 item.json
    print("读取 POE Trade zh 的 item.json...")
    with open(poe_trade_item_path, "r", encoding="utf-8") as f:
        poe_trade_items = json.load(f)
    
    # 找出所有未翻译的条目
    missing_translations = {
        key: value for key, value in name_cn.items()
        if value == "" or value is None
    }
    
    print(f"\n找到 {len(missing_translations)} 个未翻译的条目")
    
    # 构建翻译映射
    translations = {}
    matched_count = 0
    
    for full_name, cn_translation in poe_trade_items.items():
        # 提取简短名称
        short_name = extract_short_name(full_name)
        
        # 如果这个简短名称在未翻译列表中
        if short_name in missing_translations:
            # 提取中文名称（去掉基础类型部分）
            cn_parts = cn_translation.split()
            if len(cn_parts) >= 2:
                # 去掉最后的基础类型部分，只保留物品名称
                cn_name = " ".join(cn_parts[:-1])
            else:
                cn_name = cn_translation
            
            translations[short_name] = cn_name
            matched_count += 1
            print(f"✓ {short_name} -> {cn_name} (from: {full_name})")
    
    print(f"\n成功匹配 {matched_count} 个翻译")
    
    # 更新 name_cn.json
    if translations:
        print("\n更新 name_cn.json...")
        name_cn.update(translations)
        
        # 保存
        with open(name_cn_path, "w", encoding="utf-8") as f:
            json.dump(name_cn, f, ensure_ascii=False, indent=2)
        
        print(f"✓ 已更新 {len(translations)} 个翻译")
    
    # 显示仍然缺失的翻译
    still_missing = {
        key: value for key, value in name_cn.items()
        if value == "" or value is None
    }
    
    if still_missing:
        print(f"\n仍然缺失 {len(still_missing)} 个翻译：")
        for key in sorted(still_missing.keys()):
            print(f"  - {key}")
    else:
        print("\n✓ 所有条目都已翻译！")


if __name__ == "__main__":
    main()