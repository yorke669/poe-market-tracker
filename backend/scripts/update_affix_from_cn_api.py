#!/usr/bin/env python3
"""使用国服 API 的词缀翻译更新 name_cn.json"""

import json
from pathlib import Path


def load_affix_translations() -> dict:
    """加载国服 API 的词缀翻译"""
    affix_file = Path(__file__).parent.parent / "config" / "item_data_cn" / "affix_cn.json"
    
    with open(affix_file, 'r', encoding='utf-8') as f:
        return json.load(f)


def build_reverse_mapping(affix_data: dict) -> dict:
    """构建英文→中文的反向映射"""
    # 从国服 API 数据中提取英文和中文的映射
    # 这里需要根据实际数据结构来处理
    # 暂时返回空字典，后续可以扩展
    return {}


def update_name_cn():
    """更新 name_cn.json 中的词缀翻译"""
    name_file = Path(__file__).parent.parent / "config" / "item_data_cn" / "name_cn.json"
    
    with open(name_file, 'r', encoding='utf-8') as f:
        name_data = json.load(f)
    
    # 需要修正的词缀翻译（从国服 API 获取的正确翻译）
    corrections = {
        "10% increased Damage while affected by a Herald": "受捷影响时，伤害提高 10%",
        "Minions deal 10% increased Damage while you are affected by a Herald": "你受捷影响时，召唤生物的伤害提高 10%",
    }
    
    # 更新翻译
    updated_count = 0
    for key, correct_translation in corrections.items():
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
    print("使用国服 API 的词缀翻译更新 name_cn.json")
    print("=" * 80)
    print()
    
    update_name_cn()
    
    print("\n" + "=" * 80)
    print("完成！")
    print("=" * 80)


if __name__ == "__main__":
    main()