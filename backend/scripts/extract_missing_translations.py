#!/usr/bin/env python3
"""提取未翻译成功的条目"""

import json
from pathlib import Path


def main():
    """主函数"""
    
    # 文件路径
    name_cn_path = Path("/Users/xingyuke/Windows/code/ai/POE/backend/config/item_data_cn/name_cn.json")
    output_path = Path("/Users/xingyuke/Windows/code/ai/POE/backend/config/item_data_cn/name_cn_未成功.json")
    
    # 读取 name_cn.json
    print("读取 name_cn.json...")
    with open(name_cn_path, "r", encoding="utf-8") as f:
        name_cn = json.load(f)
    
    print(f"总条目数: {len(name_cn)}")
    
    # 找出未翻译的条目
    missing = {k: v for k, v in name_cn.items() if v == "" or v is None}
    
    print(f"未翻译条目数: {len(missing)}")
    
    # 保存到新文件
    print(f"\n保存到 {output_path}...")
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(missing, f, ensure_ascii=False, indent=2)
    
    print(f"✓ 已保存 {len(missing)} 个未翻译条目")
    
    # 显示前 20 个
    print(f"\n未翻译条目示例:")
    for i, key in enumerate(list(missing.keys())[:20]):
        print(f"  {i+1}. {key}")


if __name__ == "__main__":
    main()