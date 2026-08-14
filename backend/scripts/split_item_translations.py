#!/usr/bin/env python3
"""拆分 item.json 为 item_base_type.json 和 item_name.json"""

import json
from pathlib import Path


def main():
    """主函数"""
    
    # 文件路径
    item_json_path = Path("/Users/xingyuke/Windows/code/ai/POE/backend/config/zh-en/item.json")
    base_type_cn_path = Path("/Users/xingyuke/Windows/code/ai/POE/backend/config/item_data_cn/base_type_cn.json")
    output_dir = Path("/Users/xingyuke/Windows/code/ai/POE/backend/config/zh-en")
    
    # 读取 item.json
    print("读取 item.json...")
    with open(item_json_path, "r", encoding="utf-8") as f:
        item_data = json.load(f)
    
    # 读取 base_type_cn.json
    print("读取 base_type_cn.json...")
    with open(base_type_cn_path, "r", encoding="utf-8") as f:
        base_type_cn = json.load(f)
    
    # 构建中文到英文的反向映射
    cn_to_en_base_type = {}
    for en_base, cn_base in base_type_cn.items():
        # 处理多个中文翻译的情况（用 | 分隔）
        if "|" in cn_base:
            for cn_part in cn_base.split("|"):
                cn_to_en_base_type[cn_part] = en_base
        else:
            cn_to_en_base_type[cn_base] = en_base
    
    print(f"基础类型映射: {len(cn_to_en_base_type)} 个")
    
    # 拆分物品名称和基础类型
    item_names = {}
    item_base_types = {}
    
    matched_count = 0
    unmatched_count = 0
    
    for en_full_name, cn_full_name in item_data.items():
        # 检查中文是否有空格
        if " " in cn_full_name:
            # 分离中文部分
            cn_parts = cn_full_name.split()
            
            # 尝试匹配基础类型（从后往前匹配）
            matched = False
            for i in range(len(cn_parts) - 1, 0, -1):
                # 尝试组合后面的部分作为基础类型
                cn_base_candidate = " ".join(cn_parts[i:])
                
                # 检查是否在映射中
                if cn_base_candidate in cn_to_en_base_type:
                    # 找到匹配的基础类型
                    en_base_type = cn_to_en_base_type[cn_base_candidate]
                    cn_item_name = " ".join(cn_parts[:i])
                    
                    # 检查英文部分是否以该基础类型结尾
                    if en_full_name.endswith(en_base_type):
                        # 提取英文物品名称
                        en_item_name = en_full_name[:-len(en_base_type)].strip()
                        
                        # 保存映射
                        if en_item_name and cn_item_name:
                            item_names[en_item_name] = cn_item_name
                            matched_count += 1
                            
                            # 记录基础类型映射（如果还没有）
                            if en_base_type not in item_base_types:
                                item_base_types[en_base_type] = cn_base_candidate
                        
                        matched = True
                        break
            
            if not matched:
                unmatched_count += 1
                # 如果没有匹配到，尝试其他方法
                # 例如：直接取最后一个词作为基础类型
                if len(cn_parts) >= 2:
                    cn_base_candidate = cn_parts[-1]
                    if cn_base_candidate in cn_to_en_base_type:
                        en_base_type = cn_to_en_base_type[cn_base_candidate]
                        cn_item_name = " ".join(cn_parts[:-1])
                        
                        if en_full_name.endswith(en_base_type):
                            en_item_name = en_full_name[:-len(en_base_type)].strip()
                            
                            if en_item_name and cn_item_name:
                                item_names[en_item_name] = cn_item_name
                                matched_count += 1
                                
                                if en_base_type not in item_base_types:
                                    item_base_types[en_base_type] = cn_base_candidate
    
    print(f"\n匹配结果:")
    print(f"  成功匹配: {matched_count}")
    print(f"  未匹配: {unmatched_count}")
    
    # 保存结果
    print("\n保存结果...")
    
    # 保存 item_name.json
    item_name_path = output_dir / "item_name.json"
    with open(item_name_path, "w", encoding="utf-8") as f:
        json.dump(item_names, f, ensure_ascii=False, indent=2)
    print(f"✓ 已保存 {len(item_names)} 个物品名称到 {item_name_path}")
    
    # 保存 item_base_type.json
    item_base_type_path = output_dir / "item_base_type.json"
    with open(item_base_type_path, "w", encoding="utf-8") as f:
        json.dump(item_base_types, f, ensure_ascii=False, indent=2)
    print(f"✓ 已保存 {len(item_base_types)} 个基础类型到 {item_base_type_path}")
    
    # 显示一些示例
    print("\n物品名称示例:")
    for i, (en, cn) in enumerate(list(item_names.items())[:10]):
        print(f"  {en} -> {cn}")
    
    print("\n基础类型示例:")
    for i, (en, cn) in enumerate(list(item_base_types.items())[:10]):
        print(f"  {en} -> {cn}")


if __name__ == "__main__":
    main()