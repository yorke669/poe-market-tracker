#!/usr/bin/env python3
"""从 zh-en/item.json 修复未翻译的条目"""

import json
import re
from pathlib import Path


def extract_short_name(full_name: str) -> str:
    """从完整物品名称中提取简短名称"""
    
    # 常见的基础类型列表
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
        # 地图相关
        "Map", "Map (Atlas of Worlds)", "Map (The Awakening)", "Map (Legacy)",
        # 药剂
        "Life Flask", "Mana Flask", "Hybrid Flask", "Utility Flask",
        "Stibnite Flask", "Ruby Flask", "Sapphire Flask", "Topaz Flask",
        "Quartz Flask", "Jade Flask", "Granite Flask", "Basalt Flask",
        "Sulphur Flask", "Silver Flask", "Bismuth Flask", "Iron Flask",
        # 其他常见后缀
        "Jewel", "Cluster Jewel", "Small Cluster Jewel", "Medium Cluster Jewel", "Large Cluster Jewel",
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


def extract_cn_name(cn_translation: str) -> str:
    """从中文翻译中提取物品名称（去掉基础类型）"""
    
    # 常见的中文基础类型
    cn_base_types = [
        "重革腰带", "皮革腰带", "扣链腰带", "饰布腰带", "布质腰带",
        "深渊腰带", "水晶腰带", "先锋腰带", "简易腰带",
        "紫晶戒指", "珊瑚戒指", "铁戒指", "海灵戒指", "金戒指",
        "红玉戒指", "蓝玉戒指", "翠玉戒指", "钻石戒指", "月影戒指",
        "双色戒指", "三相戒指", "未镶戒指", "蛋白石戒指", "钢戒",
        "蔚蓝戒指", "朱砂戒指", "裂隙戒指",
        "珊瑚护身符", "海灵护身符", "琥珀护身符", "翠玉护身符", "天蓝护身符",
        "金护身符", "黑曜护身符", "绿松护身符", "玛瑙护身符",
        "黄玉护身符", "大理石护身符",
        "铁面具", "镀金头盔", "士兵之盔", "轻盔", "艾兹麦面具",
        "噩梦轻盔", "皇家轻盔", "永恒轻盔", "权贵头冠", "瓦尔面具",
        "罪人三角帽", "狮皮帽", "丝绒兜帽", "皮革帽", "熊皮帽",
        "狼皮帽", "猎鹰帽", "瘟疫面具", "铁盔", "锥形头盔",
        "角斗头盔", "掠夺者头盔", "三角帽", "猎人兜帽", "熊皮兜帽",
        "简易法衣", "丝绒法衣", "学者法衣", "智者法衣", "瓦尔法衣",
        "祭礼法衣", "寡妇法衣", "圣洁法衣", " Carnal Armour", "刺客法衣",
        "命运皮甲", "吸血鬼甲", "烈日皮甲", "噩梦皮甲", "全套皮甲",
        "鳗皮甲", "全套鳞甲", "战士锁甲", "野战板甲", "骑士锁甲",
        "全套板甲", "优雅链甲", "闪耀链甲", "链甲", "全套链甲",
        "环甲", "鳞甲", "全套鳞甲", "板甲", "铜板甲",
        "泰坦板甲", "荣耀板甲", "竞技板甲", "星灵板甲", "黄金板甲",
        "圣战板甲",
        "铁护手", "镀金护手", "钢护手", "古董护手",
        "生皮手套", "羊皮手套", "鹿皮手套", "小牛皮手套",
        "鳗皮手套", "鲨皮手套", "羚羊皮手套", "潜行手套",
        "铜手套", "铁手套", "钢手套", "镀金手套",
        "古董手套", "双色手套", "泰坦护手",
        "九头蛇护手", "龙鳞护手", "瓦尔护手",
        "铁胫甲", "钢胫甲", "镀金胫甲", "古董胫甲",
        "潜行靴", "生皮靴", "羊皮靴", "鹿皮靴",
        "小牛皮靴", "鳗皮靴", "鲨皮靴", "羚羊皮靴",
        "潜行靴", "铜靴", "铁靴", "钢靴",
        "镀金靴", "古董靴", "双色靴", "泰坦胫甲",
        "九头蛇胫甲", "龙鳞胫甲", "瓦尔胫甲",
        "扭曲法杖", "螺旋法杖", "征召法杖", "亵渎法杖",
        "阴森法杖", "神圣法杖", "蛋白石法杖", "龙卷法杖",
        "锯齿箭袋", "鲨齿箭袋", "宽头箭袋", "穿透箭袋",
        "尖头箭袋", "火焰箭袋", "重型箭袋",
        "钴蓝珠宝", "翠绿珠宝", "赤红珠宝", "三相珠宝",
        "永恒珠宝", "大型星团珠宝", "中型星团珠宝", "小型星团珠宝",
        "妄想症", "残酷约束", "优雅的傲慢", "荣耀的虚荣", "致命的骄傲", "好战的信仰",
        "小型天赋技能护身符", "中型天赋技能护身符",
        "宏大光谱", "分裂人格", "希望之线",
        "督军之触", "先祖指引",
        "钓鱼竿", "药剂", "功能药剂", "暴击功能药剂",
        "地图", "异界图鉴", "觉醒", "遗产",
        "生命药剂", "魔力药剂", "复合药剂", "功能药剂",
        "迷雾药剂", "红玉药剂", "蓝玉药剂", "黄玉药剂",
        "石英药剂", "翠玉药剂", "花岗岩药剂", "玄武岩药剂",
        "硫磺药剂", "银药剂", "铋药剂", "坚铁药剂",
        "珠宝", "星团珠宝", "小型星团珠宝", "中型星团珠宝", "大型星团珠宝",
    ]
    
    # 按长度降序排序
    cn_base_types_sorted = sorted(cn_base_types, key=len, reverse=True)
    
    for base_type in cn_base_types_sorted:
        if cn_translation.endswith(base_type):
            # 提取物品名称（去掉基础类型和前面的空格）
            cn_name = cn_translation[:-len(base_type)].strip()
            if cn_name:
                return cn_name
    
    # 如果没有匹配到基础类型，返回原翻译
    return cn_translation


def main():
    """主函数"""
    
    # 文件路径
    name_cn_path = Path("/Users/xingyuke/Windows/code/ai/POE/backend/config/item_data_cn/name_cn.json")
    zh_en_item_path = Path("/Users/xingyuke/Windows/code/ai/POE/backend/config/zh-en/item.json")
    
    # 读取 name_cn.json
    print("读取 name_cn.json...")
    with open(name_cn_path, "r", encoding="utf-8") as f:
        name_cn = json.load(f)
    
    # 读取 zh-en/item.json
    print("读取 zh-en/item.json...")
    with open(zh_en_item_path, "r", encoding="utf-8") as f:
        zh_en_items = json.load(f)
    
    # 找出所有未翻译的条目
    missing_translations = {
        key: value for key, value in name_cn.items()
        if value == "" or value is None
    }
    
    print(f"\n找到 {len(missing_translations)} 个未翻译的条目")
    
    # 构建翻译映射
    translations = {}
    matched_count = 0
    
    for full_name, cn_translation in zh_en_items.items():
        # 提取简短名称
        short_name = extract_short_name(full_name)
        
        # 如果这个简短名称在未翻译列表中
        if short_name in missing_translations:
            # 提取中文名称（去掉基础类型部分）
            cn_name = extract_cn_name(cn_translation)
            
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
        print(f"\n仍然缺失 {len(still_missing)} 个翻译")
    else:
        print("\n✓ 所有条目都已翻译！")


if __name__ == "__main__":
    main()