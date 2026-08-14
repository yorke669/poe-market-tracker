#!/usr/bin/env python3
"""提取并补齐未翻译的物品数据"""

import json
from pathlib import Path

# 翻译映射表
TRANSLATIONS = {
    # base_type_cn.json 未翻译项
    "Pitbulls|Canines|The Wilds": "斗牛犬|犬科|荒野",
    "Goat Shamans|Primates|The Wilds": "山羊萨满|灵长类|荒野",
    "Spiders|Arachnids|The Caverns": "蜘蛛|蛛形纲|洞穴",
    "Rhoas|Avians|The Sands": "骇鸟|鸟类|沙漠",
    "Arachnoscorpions|Arachnids|The Caverns": "蛛蝎|蛛形纲|洞穴",
    "Parasites|Insects|The Caverns": "寄生虫|昆虫|洞穴",
    "Scorpions|Arachnids|The Caverns": "蝎子|蛛形纲|洞穴",
    "Retches|Avians|The Sands": "吐息鸟|鸟类|沙漠",
    "Cockerels|Avians|The Sands": "雄鸡|鸟类|沙漠",
    "Plummeting Ursae|Ursae|The Wilds": "坠击熊|熊类|荒野",
    "Hellions|Felines|The Wilds": "地狱猫|猫科|荒野",
    "Wolves|Canines|The Wilds": "狼|犬科|荒野",
    "Carrion Insects|Insects|The Caverns": "腐肉昆虫|昆虫|洞穴",
    "Octopuses|Cephalopods|The Deep": "章鱼|头足类|深海",
    "Sea Witches|Cephalopods|The Deep": "海巫|头足类|深海",
    "Devourers|Arachnids|The Caverns": "吞噬者|蛛形纲|洞穴",
    "Shield Crabs|Crustaceans|The Deep": "盾蟹|甲壳类|深海",
    "Spider Crabs|Crustaceans|The Deep": "蜘蛛蟹|甲壳类|深海",
    "Karui Hounds|Canines|The Wilds": "卡鲁猎犬|犬科|荒野",
    "Tigers|Felines|The Wilds": "虎|猫科|荒野",
    "Gargantuans|Ursae|The Wilds": "巨兽|熊类|荒野",
    "Ape Chieftains|Unnaturals|The Wilds": "猿族酋长|异类|荒野",
    "Gem Frogs|Amphibians|The Deep": "宝石蛙|两栖类|深海",
    "Vultures|Avians|The Sands": "秃鹫|鸟类|沙漠",
    "Goatmen|Primates|The Wilds": "羊人|灵长类|荒野",
    "Spawn|Cephalopods|The Deep": "幼体|头足类|深海",
    "Maws|Amphibians|The Deep": "巨口蛙|两栖类|深海",
    "Apes|Primates|The Wilds": "猿|灵长类|荒野",
    "Lynxes|Felines|The Wilds": "猞猁|猫科|荒野",
    "Bulls|Unnaturals|The Wilds": "公牛|异类|荒野",
    "Carrion Queens|Insects|The Caverns": "腐肉女王|昆虫|洞穴",
    "Goliaths|Unnaturals|The Wilds": "巨人|异类|荒野",
    "Crabs|Crustaceans|The Deep": "蟹|甲壳类|深海",
    "Snakes|Reptiles|The Sands": "蛇|爬行类|沙漠",
    "Chimerals|Reptiles|The Sands": "奇美拉|爬行类|沙漠",
    "Ape Chieftains|Primates|The Wilds": "猿族酋长|灵长类|荒野",
    "Sand Spitters|Crustaceans|The Deep": "喷沙蟹|甲壳类|深海",
    "Hounds|Canines|The Wilds": "猎犬|犬科|荒野",
    "Leapers|Insects|The Caverns": "跳跃者|昆虫|洞穴",
    "Rhexes|Avians|The Sands": "骇鸟|鸟类|沙漠",
    "Lurchers|Crustaceans|The Deep": "潜伏蟹|甲壳类|深海",
    "Watchers|Cephalopods|The Deep": "守望者|头足类|深海",
    "Shield Crab Talisman": "盾蟹魔符",
    "Rhex Talisman": "骇鸟魔符",
    "Wolf Alpha Talisman": "狼王魔符",
    "Pearlescent Amulet": "珠光护身符",
    "Assembled Eye Jewel": "组装之凝珠宝",
    "Ghostflame Blade": "鬼焰之刃",
    
    # name_cn.json 未翻译项 - Talisman 系列
    "Deceptive Astrolabe": "欺诈星盘",
    "Chieftain Talisman": "酋长魔符",
    "Carrion Queen Talisman": "腐肉女王魔符",
    "Fenumal Talisman": "费努魔符",
    "Vulture Talisman": "秃鹫魔符",
    "Cobra Talisman": "眼镜蛇魔符",
    "Watcher Talisman": "守望者魔符",
    "Great Maw Talisman": "巨口魔符",
    "Goatman Talisman": "羊人魔符",
    "Croaker Talisman": "蛙鸣魔符",
    "Scorpion Talisman": "蝎子魔符",
    "Retch Talisman": "吐息鸟魔符",
    "Taurus Talisman": "金牛魔符",
    "Hybrid Arachnid Talisman": "混血蛛魔符",
    "Blood Viper Talisman": "血蛇魔符",
    "Squid Talisman": "鱿鱼魔符",
    "Tiger Talisman": "虎魔符",
    "Plagued Arachnid Talisman": "瘟疫蛛魔符",
    "Goliath Talisman": "巨人魔符",
    "Gargantuan Talisman": "巨兽魔符",
    "Black Widow Talisman": "黑寡妇魔符",
    "Spider Crab Talisman": "蜘蛛蟹魔符",
    "Wolf Alpha Talisman": "狼王魔符",
    "Sand Spitter Talisman": "喷沙蟹魔符",
    "Saqawine Talisman": "萨卡温魔符",
    "Flame Hellion Talisman": "火焰地狱猫魔符",
    "Craicic Talisman": "克莱西魔符",
    "Frost Hellion Talisman": "冰霜地狱猫魔符",
    "Savage Crab Talisman": "野蛮蟹魔符",
    "Scrabbler Talisman": "爬行者魔符",
    "Magma Hound Talisman": "岩浆猎犬魔符",
    "Octopus Talisman": "章鱼魔符",
    "Rhoa Talisman": "骇鸟魔符",
    "Farric Talisman": "法瑞克魔符",
    "Ursa Talisman": "熊魔符",
    "Chimeral Talisman": "奇美拉魔符",
    "Ape Talisman": "猿魔符",
    "Devourer Talisman": "吞噬者魔符",
    "Pitbull Talisman": "斗牛犬魔符",
    "Lynx Talisman": "猞猁魔符",
    "Craicic Croaker": "克莱西蛙",
    
    # Blighted Map 系列
    "Blighted Map (Tier 16)": "腐化地图 (阶级 16)",
    "Blighted Map (Tier 1)": "腐化地图 (阶级 1)",
    "Blighted Map (Tier 15)": "腐化地图 (阶级 15)",
    "Blighted Map (Tier 14)": "腐化地图 (阶级 14)",
    "Blighted Map (Tier 13)": "腐化地图 (阶级 13)",
    "Blighted Map (Tier 3)": "腐化地图 (阶级 3)",
    "Blighted Map (Tier 12)": "腐化地图 (阶级 12)",
    "Blighted Map (Tier 2)": "腐化地图 (阶级 2)",
    "Blighted Map (Tier 6)": "腐化地图 (阶级 6)",
    "Blighted Map (Tier 7)": "腐化地图 (阶级 7)",
    "Blighted Map (Tier 4)": "腐化地图 (阶级 4)",
    "Blighted Map (Tier 11)": "腐化地图 (阶级 11)",
    "Blighted Map (Tier 8)": "腐化地图 (阶级 8)",
    "Blighted Map (Tier 5)": "腐化地图 (阶级 5)",
    "Blighted Map (Tier 10)": "腐化地图 (阶级 10)",
    "Blighted Map (Tier 9)": "腐化地图 (阶级 9)",
    "Blight-ravaged Map (Tier 16)": "腐化肆虐地图 (阶级 16)",
    
    # 其他物品
    "Broken Mirror of Kalandra": "破碎的卡兰德之镜",
    "Scrying Orb": "占卜宝珠",
    "Dead Man's Sulphur": "死者的硫磺",
    
    # Delirium Orb 系列
    "Cartographers Delirium Orb": "制图师谵妄球",
    "Armoursmiths Delirium Orb": "护甲师谵妄球",
    "Blacksmiths Delirium Orb": "铁匠谵妄球",
    "Jewellers Delirium Orb": "珠宝师谵妄球",
    "Thaumaturges Delirium Orb": "奇术师谵妄球",
    "Diviners Delirium Orb": "占卜师谵妄球",
    
    # 命运卡系列
    "Assassins Favour": "刺客的恩惠",
    "Atziris Arsenal": "阿兹里的军火库",
    "Azyrans Reward": "阿兹兰的奖赏",
    "Bowyers Dream": "制弓师的梦想",
    "Brush Paint And Palette": "画笔、颜料和调色板",
    "Akils Prophecy": "阿基尔的预言",
    "Alivias Grace": "阿丽维亚的恩典",
    "A Mothers Parting Gift": "母亲的临别赠礼",
    "Anarchys Price": "无序的代价",
    "Assassins Gift": "刺客的礼物",
    "Brothers Gift": "兄弟的礼物",
    "Brothers Stash": "兄弟的私藏",
    "Camerias Cut": "卡梅里亚的份额",
    "Demigods Wager": "半神的赌注",
    "Diallas Subjugation": "戴拉的被征服",
    "Doryanis Epiphany": "多里亚尼的顿悟",
    "Gemcutters Mercy": "宝石匠的怜悯",
    "Lantadors Lost Love": "兰塔多的失落之爱",
    "Lysahs Respite": "莱莎的安息",
    "Nooks Crown": "努克的皇冠",
}


def fix_translations(file_path: Path) -> tuple[int, list[str]]:
    """修复翻译文件，返回修复数量和修复项列表"""
    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    fixed_count = 0
    fixed_items = []
    
    for key, value in data.items():
        if value == "" and key in TRANSLATIONS:
            data[key] = TRANSLATIONS[key]
            fixed_count += 1
            fixed_items.append(f"  {key}: {TRANSLATIONS[key]}")
    
    # 写回文件
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    return fixed_count, fixed_items


def main():
    base_dir = Path(__file__).parent.parent / "config" / "item_data_cn"
    
    print("=" * 80)
    print("POE 物品翻译补齐报告")
    print("=" * 80)
    
    # 处理 base_type_cn.json
    base_type_file = base_dir / "base_type_cn.json"
    if base_type_file.exists():
        count, items = fix_translations(base_type_file)
        print(f"\n【base_type_cn.json】修复 {count} 项：")
        for item in items:
            print(item)
    
    # 处理 name_cn.json
    name_file = base_dir / "name_cn.json"
    if name_file.exists():
        count, items = fix_translations(name_file)
        print(f"\n【name_cn.json】修复 {count} 项：")
        for item in items[:20]:  # 只显示前20项
            print(item)
        if len(items) > 20:
            print(f"  ... 还有 {len(items) - 20} 项")
    
    print("\n" + "=" * 80)
    print("翻译补齐完成！")
    print("=" * 80)


if __name__ == "__main__":
    main()