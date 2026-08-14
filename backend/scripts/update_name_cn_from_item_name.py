#!/usr/bin/env python3
"""使用 item_name.json 更新 name_cn.json"""

import json
from pathlib import Path


def normalize_name(name: str) -> str:
    """标准化名称（移除单引号）"""
    return name.replace("'", "").replace("'", "")


def main():
    """主函数"""
    
    # 文件路径
    name_cn_path = Path("/Users/xingyuke/Windows/code/ai/POE/backend/config/item_data_cn/name_cn.json")
    item_name_path = Path("/Users/xingyuke/Windows/code/ai/POE/backend/config/zh-en/item_name.json")
    
    # 读取文件
    print("读取 name_cn.json...")
    with open(name_cn_path, "r", encoding="utf-8") as f:
        name_cn = json.load(f)
    
    print("读取 item_name.json...")
    with open(item_name_path, "r", encoding="utf-8") as f:
        item_name = json.load(f)
    
    # 找出所有未翻译的条目
    missing_translations = {
        key: value for key, value in name_cn.items()
        if value == "" or value is None
    }
    
    print(f"\n找到 {len(missing_translations)} 个未翻译的条目")
    
    # 构建标准化映射（处理单引号兼容性）
    item_name_normalized = {}
    for en_name, cn_name in item_name.items():
        normalized = normalize_name(en_name)
        item_name_normalized[normalized] = (en_name, cn_name)
    
    # 匹配翻译
    translations = {}
    matched_count = 0
    
    for missing_name in missing_translations.keys():
        normalized_missing = normalize_name(missing_name)
        
        if normalized_missing in item_name_normalized:
            en_name, cn_name = item_name_normalized[normalized_missing]
            translations[missing_name] = cn_name
            matched_count += 1
            print(f"✓ {missing_name} -> {cn_name}")
    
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
    
    # 显示仍然缺失的前 20 个
    if still_missing:
        print(f"\n仍然缺失的前 20 个条目:")
        for i, key in enumerate(list(still_missing.keys())[:20]):
            print(f"  {i+1}. {key}")


if __name__ == "__main__":
    main()