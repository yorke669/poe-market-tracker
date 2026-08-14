#!/usr/bin/env python3
"""重新处理所有 Foulborn 开头的物品翻译"""

import json
from pathlib import Path


def main():
    """主函数"""
    
    # 文件路径
    name_cn_path = Path("/Users/xingyuke/Windows/code/ai/POE/backend/config/item_data_cn/name_cn.json")
    
    # 读取 name_cn.json
    print("读取 name_cn.json...")
    with open(name_cn_path, "r", encoding="utf-8") as f:
        name_cn = json.load(f)
    
    print(f"总条目数: {len(name_cn)}")
    
    # 找出所有 Foulborn 开头的条目
    foulborn_items = {k: v for k, v in name_cn.items() if k.startswith('Foulborn ')}
    print(f"\nFoulborn 开头的条目数: {len(foulborn_items)}")
    
    # 重新翻译
    translations = {}
    matched_count = 0
    not_found_count = 0
    
    print("\n重新处理 Foulborn 物品...")
    for item_name, old_translation in foulborn_items.items():
        # 去掉 Foulborn 前缀
        base_name = item_name[len('Foulborn '):].strip()
        
        # 查找基础物品的翻译
        if base_name in name_cn and name_cn[base_name]:
            # 组合翻译：秽生 + 基础物品翻译
            new_translation = '秽生' + name_cn[base_name]
            translations[item_name] = new_translation
            matched_count += 1
            print(f"✓ {item_name} -> {new_translation}")
        else:
            not_found_count += 1
            print(f"✗ {item_name} (基础物品未找到: {base_name})")
    
    print(f"\n成功匹配: {matched_count}")
    print(f"未找到基础物品: {not_found_count}")
    
    # 更新 name_cn.json
    if translations:
        print("\n更新 name_cn.json...")
        name_cn.update(translations)
        
        # 保存
        with open(name_cn_path, "w", encoding="utf-8") as f:
            json.dump(name_cn, f, ensure_ascii=False, indent=2)
        
        print(f"✓ 已更新 {len(translations)} 个翻译")
    
    # 统计结果
    still_missing = {k: v for k, v in name_cn.items() if v == "" or v is None}
    
    print(f"\n翻译完成情况:")
    print(f"  总条目数: {len(name_cn)}")
    print(f"  已翻译: {len(name_cn) - len(still_missing)} ({(len(name_cn) - len(still_missing))/len(name_cn)*100:.1f}%)")
    print(f"  未翻译: {len(still_missing)} ({len(still_missing)/len(name_cn)*100:.1f}%)")


if __name__ == "__main__":
    main()