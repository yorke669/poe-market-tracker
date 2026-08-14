#!/usr/bin/env python3
"""从 POE Trade zh 插件提取翻译数据"""

import json
from pathlib import Path


def load_poe_trade_data():
    """加载 POE Trade zh 插件的翻译数据"""
    poe_trade_dir = Path("/Users/xingyuke/Windows/code/ai/POE/POE Trade zh - cxy3.28.260314")
    
    # 加载物品名称翻译
    item_file = poe_trade_dir / "json" / "item.json"
    with open(item_file, 'r', encoding='utf-8') as f:
        item_translations = json.load(f)
    
    # 加载天赋节点翻译
    passives_file = poe_trade_dir / "json" / "passivesNotable.json"
    with open(passives_file, 'r', encoding='utf-8') as f:
        passives_translations = json.load(f)
    
    return item_translations, passives_translations


def update_name_cn(item_translations: dict):
    """更新 name_cn.json"""
    name_file = Path(__file__).parent.parent / "config" / "item_data_cn" / "name_cn.json"
    
    with open(name_file, 'r', encoding='utf-8') as f:
        existing_data = json.load(f)
    
    # 合并翻译数据（POE Trade 的优先）
    merged_data = {**existing_data, **item_translations}
    
    # 写回文件
    with open(name_file, 'w', encoding='utf-8') as f:
        json.dump(merged_data, f, ensure_ascii=False, indent=2)
    
    print(f"✓ 更新 name_cn.json：新增 {len(item_translations)} 条翻译")


def create_passives_cn(passives_translations: dict):
    """创建天赋节点翻译文件"""
    passives_file = Path(__file__).parent.parent / "config" / "item_data_cn" / "passives_cn.json"
    
    # 转换格式：{name: {n: 中文名, d: 描述}}
    formatted_data = {}
    for key, value in passives_translations.items():
        if isinstance(value, dict) and 'n' in value:
            formatted_data[key] = value
    
    with open(passives_file, 'w', encoding='utf-8') as f:
        json.dump(formatted_data, f, ensure_ascii=False, indent=2)
    
    print(f"✓ 创建 passives_cn.json：{len(formatted_data)} 条天赋节点翻译")


def main():
    print("=" * 80)
    print("从 POE Trade zh 插件提取翻译数据")
    print("=" * 80)
    
    # 加载数据
    item_translations, passives_translations = load_poe_trade_data()
    
    print(f"\n加载完成：")
    print(f"  - 物品名称：{len(item_translations)} 条")
    print(f"  - 天赋节点：{len(passives_translations)} 条")
    
    # 更新翻译文件
    print(f"\n更新翻译文件...")
    update_name_cn(item_translations)
    create_passives_cn(passives_translations)
    
    print("\n" + "=" * 80)
    print("提取完成！")
    print("=" * 80)


if __name__ == "__main__":
    main()