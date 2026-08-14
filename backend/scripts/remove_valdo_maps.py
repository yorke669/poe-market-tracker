#!/usr/bin/env python3
"""从 name_cn.json 中移除瓦尔多地图的条目"""

import json
import yaml
from pathlib import Path


def main():
    """主函数"""
    
    # 文件路径
    name_cn_path = Path("/Users/xingyuke/Windows/code/ai/POE/backend/config/item_data_cn/name_cn.json")
    valdomap_path = Path("/Users/xingyuke/Windows/code/ai/POE/backend/config/item_data/valdomap.yaml")
    
    # 读取 name_cn.json
    print("读取 name_cn.json...")
    with open(name_cn_path, "r", encoding="utf-8") as f:
        name_cn = json.load(f)
    
    print(f"总条目数: {len(name_cn)}")
    
    # 读取 valdomap.yaml
    print("\n读取 valdomap.yaml...")
    with open(valdomap_path, "r", encoding="utf-8") as f:
        valdomap_data = yaml.safe_load(f)
    
    # 提取瓦尔多地图的名称
    valdo_names = set()
    for item in valdomap_data.get("items", []):
        name_en = item.get("name_en")
        if name_en:
            valdo_names.add(name_en)
    
    print(f"瓦尔多地图数量: {len(valdo_names)}")
    
    # 检查在 name_cn.json 中有多少
    found_count = 0
    for name in valdo_names:
        if name in name_cn:
            found_count += 1
    
    print(f"在 name_cn.json 中找到: {found_count} 个")
    
    # 移除瓦尔多地图的条目
    print("\n移除瓦尔多地图条目...")
    removed_count = 0
    for name in valdo_names:
        if name in name_cn:
            del name_cn[name]
            removed_count += 1
            print(f"✓ 移除: {name}")
    
    print(f"\n成功移除 {removed_count} 个条目")
    
    # 保存更新后的 name_cn.json
    print("\n保存 name_cn.json...")
    with open(name_cn_path, "w", encoding="utf-8") as f:
        json.dump(name_cn, f, ensure_ascii=False, indent=2)
    
    print(f"✓ 已保存，剩余条目数: {len(name_cn)}")
    
    # 统计翻译情况
    translated = sum(1 for v in name_cn.values() if v and v != "")
    missing = len(name_cn) - translated
    
    print(f"\n翻译完成情况:")
    print(f"  总条目数: {len(name_cn)}")
    print(f"  已翻译: {translated} ({translated/len(name_cn)*100:.1f}%)")
    print(f"  未翻译: {missing} ({missing/len(name_cn)*100:.1f}%)")


if __name__ == "__main__":
    main()