#!/usr/bin/env python3
"""处理带前缀的物品名称翻译（保留前缀翻译）"""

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
    
    # 找出未翻译的条目
    missing = {k: v for k, v in name_cn.items() if v == "" or v is None}
    print(f"未翻译条目数: {len(missing)}")
    
    # 前缀翻译映射
    prefix_translations = {
        'Foulborn': '秽生',
        'Bloodied': '染血',
        'Blighted': '凋零',
        'Hollowed': '空洞',
        'Decaying': '腐朽',
        'Rotting': '腐烂',
        'Putrid': '腐臭',
        'Virulent': '剧毒',
        'Pestilent': '瘟疫',
        'Contagious': '传染',
        'Infected': '感染',
        'Plagued': '瘟疫',
        'Tainted': '污浊',
        'Corrupted': '腐化',
        'Blight-ridden': '凋零'
    }
    
    # 处理带前缀的物品
    translations = {}
    matched_count = 0
    
    print("\n处理带前缀的物品...")
    for item_name in missing.keys():
        # 检查是否有前缀
        for prefix, prefix_cn in prefix_translations.items():
            if item_name.startswith(prefix + ' '):
                # 去掉前缀
                base_name = item_name[len(prefix):].strip()
                
                # 查找基础物品的翻译
                if base_name in name_cn and name_cn[base_name]:
                    # 组合翻译：前缀翻译 + 基础物品翻译
                    full_translation = prefix_cn + name_cn[base_name]
                    translations[item_name] = full_translation
                    matched_count += 1
                    print(f"✓ {item_name} -> {full_translation} ({prefix_cn} + {name_cn[base_name]})")
                break
    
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
    still_missing = {k: v for k, v in name_cn.items() if v == "" or v is None}
    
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