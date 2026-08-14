#!/usr/bin/env python3
"""修复 name_cn.json 中未翻译的条目（智能提取基础类型）"""

import json
import re
from pathlib import Path
from collections import Counter


def normalize_name(name: str) -> str:
    """标准化名称（移除单引号）"""
    return name.replace("'", "").replace("'", "")


def build_base_type_mapping(zh_en_items: dict) -> dict:
    """从 zh-en/item.json 构建基础类型映射"""
    
    # 英文基础类型 -> 中文基础类型 映射
    base_type_map = {}
    
    # 常见的英文基础类型后缀
    en_base_types = [
        "Heavy Belt", "Leather Belt", "Chain Belt", "Rustic Sash", "Cloth Belt",
        "Stygian Vise", "Crystal Belt", "Vanguard Belt", "Simplex Sash",
        "Amethyst Ring", "Coral Ring", "Iron Ring", "Paua Ring", "Gold Ring",
        "Topaz Ring", "Sapphire Ring", "Ruby Ring", "Diamond Ring", "Moonstone Ring",
        "Two-Stone Ring", "Prismatic Ring", "Unset Ring", "Opal Ring", "Steel Ring",
        "Cerulean Ring", "Vermillion Ring", "Breach Ring",
        "Coral Amulet", "Paua Amulet", "Amber Amulet", "Jade Amulet", "Lapis Amulet",
        "Gold Amulet", "Onyx Amulet", "Turquoise Amulet", "Agate Amulet",
        "Citrine Amulet", "Marble Amulet",
        "Iron Mask", "Plated Helmet", "Soldier Helmet", "Sallet Helmet",
        "Ezomyte Burgonet", "Nightmare Bascinet", "Royal Burgonet", "Eternal Burgonet",
        "Hubris Circlet", "Vaal Mask", "Sinner Tricorne", "Lion Pelt",
        "Silken Hood", "Leather Cap", "Ursine Pelt", "Wolf Pelt", "Falconer Helm",
        "Plague Mask", "Iron Helm", "Cone Helmet", "Gladiator Helmet",
        "Reaver Helmet", "Tricorne", "Hunter Hood", "Ursine Hood",
        "Simple Robe", "Silk Robe", "Scholar Robe", "Savant's Robe",
        "Vaal Regalia", "Sacrificial Garb", "Widowsilk Robe", "Vestment of the Light",
        "Carnal Armour", "Assassin's Garb", "Destiny Leather", "Vampire Shell",
        "Sun Leather", "Nightmare Leather", "Full Leather", "Eelskin Armour",
        "Full Scale Armour", "Soldier's Brigandine", "Field Lamellar",
        "Knight's Brigandine", "Full Lamellar", "Elegant Ringmail",
        "Coruscating Ringmail", "Chainmail", "Full Chainmail", "Ringmail",
        "Scale Mail", "Full Scale Mail", "Plate Vest", "Copper Plate",
        "Titanic Plate", "Glorious Plate", "Colosseum Plate", "Astral Plate",
        "Golden Plate", "Crusader Plate",
        "Iron Greaves", "Steel Greaves", "Plated Greaves", "Antique Greaves",
        "Slink Boots", "Rawhide Boots", "Goathide Boots", "Deerskin Boots",
        "Nubuck Boots", "Eelskin Boots", "Sharkskin Boots", "Shagreen Boots",
        "Stealth Boots", "Copper Boots", "Iron Boots", "Steel Boots",
        "Plated Boots", "Antique Boots", "Two-Toned Boots", "Titan Greaves",
        "Hydrascale Boots", "Dragonscale Boots", "Vaal Greaves",
        "Iron Gauntlets", "Plated Gauntlets", "Steel Gauntlets", "Antique Gauntlets",
        "Rawhide Gloves", "Goathide Gloves", "Deerskin Gloves", "Nubuck Gloves",
        "Eelskin Gloves", "Sharkskin Gloves", "Shagreen Gloves", "Stealth Gloves",
        "Copper Gloves", "Iron Gloves", "Steel Gloves", "Plated Gloves",
        "Antique Gloves", "Two-Toned Gloves", "Titan Gauntlets",
        "Hydrascale Gauntlets", "Dragonscale Gauntlets", "Vaal Gauntlets",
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
        "Corroded Tower Shield", "Buckler", "Rawhide Tower Shield",
        "Gilded Tower Shield", "Ezomyte Tower Shield", "Vaal Buckler",
        "Lacquered Buckler", "Golden Buckler", "Supreme Spiked Shield",
        "Dragonbone Shield", "Vaal Spirit Shield", "Fossilised Spirit Shield",
        "Harmonic Spirit Shield", "Titanium Spirit Shield", "Thorium Spirit Shield",
        "Crude Bow", "Driftwood Bow", "Long Bow", "Composite Bow",
        "Recurve Bow", "Decurve Bow", "Thicket Bow", "Imperial Bow",
        "Harbinger Bow", "Ranger Bow", "Assassin Bow", "Citadel Bow",
        "Steelwood Bow", "Spine Bow", "Maraketh Bow", "Rothreach Bow",
        "Sage Wand", "Serpent Wand", "Omen Wand", "Carved Wand",
        "Quartz Wand", "Spiraled Wand", "Convoking Wand", "Profane Wand",
        "Grim Wand", "Hallowed Wand", "Opal Wand", "Tornado Wand",
        "Serrated Arrow Quiver", "Sharktooth Arrow Quiver",
        "Broadhead Arrow Quiver", "Penetrating Arrow Quiver",
        "Spikepoint Arrow Quiver", "Fire Arrow Quiver", "Heavy Arrow Quiver",
        "Cobalt Jewel", "Viridian Jewel", "Crimson Jewel", "Prismatic Jewel",
        "Timeless Jewel", "Large Cluster Jewel", "Medium Cluster Jewel",
        "Small Cluster Jewel",
        "Fishing Rod", "Flask", "Utility Flask", "Critical Utility Flask",
        "Map", "Map (Atlas of Worlds)", "Map (The Awakening)", "Map (Legacy)",
        "Life Flask", "Mana Flask", "Hybrid Flask",
        "Stibnite Flask", "Ruby Flask", "Sapphire Flask", "Topaz Flask",
        "Quartz Flask", "Jade Flask", "Granite Flask", "Basalt Flask",
        "Sulphur Flask", "Silver Flask", "Bismuth Flask", "Iron Flask",
        "Etched Greatsword",  # 添加缺失的基础类型
    ]
    
    # 按长度降序排序
    en_base_types_sorted = sorted(en_base_types, key=len, reverse=True)
    
    # 从 zh-en/item.json 中提取映射
    for full_name, cn_translation in zh_en_items.items():
        # 尝试匹配英文基础类型
        for en_base in en_base_types_sorted:
            if full_name.endswith(en_base):
                # 提取物品名称
                item_name = full_name[:-len(en_base)].strip()
                
                # 提取中文基础类型（假设是最后一个词）
                cn_parts = cn_translation.split()
                if len(cn_parts) >= 2:
                    # 假设最后一个词是基础类型
                    cn_base = cn_parts[-1]
                    cn_item_name = " ".join(cn_parts[:-1])
                    
                    # 如果物品名称匹配，记录映射
                    if item_name and cn_item_name:
                        if en_base not in base_type_map:
                            base_type_map[en_base] = cn_base
                        elif base_type_map[en_base] != cn_base:
                            # 如果有冲突，记录多个可能的翻译
                            pass
                
                break
    
    return base_type_map


def extract_short_name(full_name: str, base_type_map: dict) -> str:
    """从完整物品名称中提取简短名称"""
    
    # 按长度降序排序基础类型
    base_types_sorted = sorted(base_type_map.keys(), key=len, reverse=True)
    
    for base_type in base_types_sorted:
        if full_name.endswith(base_type):
            short_name = full_name[:-len(base_type)].strip()
            if short_name:
                return short_name
    
    return full_name


def extract_cn_name(cn_translation: str, base_type_map: dict) -> str:
    """从中文翻译中提取物品名称"""
    
    # 获取所有中文基础类型
    cn_base_types = list(set(base_type_map.values()))
    
    # 按长度降序排序
    cn_base_types_sorted = sorted(cn_base_types, key=len, reverse=True)
    
    for cn_base in cn_base_types_sorted:
        if cn_translation.endswith(cn_base):
            cn_name = cn_translation[:-len(cn_base)].strip()
            if cn_name:
                return cn_name
    
    # 如果没有匹配到，尝试按空格分割
    parts = cn_translation.split()
    if len(parts) >= 2:
        return " ".join(parts[:-1])
    
    return cn_translation


def main():
    """主函数"""
    
    # 文件路径
    name_cn_path = Path("/Users/xingyuke/Windows/code/ai/POE/backend/config/item_data_cn/name_cn.json")
    zh_en_item_path = Path("/Users/xingyuke/Windows/code/ai/POE/backend/config/zh-en/item.json")
    
    # 读取文件
    print("读取 name_cn.json...")
    with open(name_cn_path, "r", encoding="utf-8") as f:
        name_cn = json.load(f)
    
    print("读取 zh-en/item.json...")
    with open(zh_en_item_path, "r", encoding="utf-8") as f:
        zh_en_items = json.load(f)
    
    # 构建基础类型映射
    print("\n构建基础类型映射...")
    base_type_map = build_base_type_mapping(zh_en_items)
    print(f"找到 {len(base_type_map)} 个基础类型映射")
    
    # 找出所有未翻译的条目
    missing_translations = {
        key: value for key, value in name_cn.items()
        if value == "" or value is None
    }
    
    print(f"\n找到 {len(missing_translations)} 个未翻译的条目")
    
    # 构建标准化映射（处理单引号兼容性）
    zh_en_normalized = {}
    for full_name, cn_translation in zh_en_items.items():
        normalized = normalize_name(full_name)
        zh_en_normalized[normalized] = (full_name, cn_translation)
    
    # 匹配翻译
    translations = {}
    matched_count = 0
    
    for missing_name in missing_translations.keys():
        normalized_missing = normalize_name(missing_name)
        
        if normalized_missing in zh_en_normalized:
            full_name, cn_translation = zh_en_normalized[normalized_missing]
            
            # 提取简短名称和中文名称
            short_name = extract_short_name(full_name, base_type_map)
            cn_name = extract_cn_name(cn_translation, base_type_map)
            
            # 确保匹配的是同一个物品
            if normalize_name(short_name) == normalized_missing:
                translations[missing_name] = cn_name
                matched_count += 1
                print(f"✓ {missing_name} -> {cn_name} (from: {full_name})")
    
    print(f"\n成功匹配 {matched_count} 个翻译")
    
    # 更新 name_cn.json
    if translations:
        print("\n更新 name_cn.json...")
        name_cn.update(translations)
        
        # 保存
        with open(name_cn_path, "w", encoding="utf-8") as f:
            json.dump(name_cn, f, ensure_ascii=False, indent=2)
        
        print(f"✓ 已更新 {len(translations)} 个翻译")
    
    # 统计结果
    still_missing = {
        key: value for key, value in name_cn.items()
        if value == "" or value is None
    }
    
    print(f"\n翻译完成情况:")
    print(f"  总条目数: {len(name_cn)}")
    print(f"  已翻译: {len(name_cn) - len(still_missing)} ({(len(name_cn) - len(still_missing))/len(name_cn)*100:.1f}%)")
    print(f"  未翻译: {len(still_missing)} ({len(still_missing)/len(name_cn)*100:.1f}%)")


if __name__ == "__main__":
    main()