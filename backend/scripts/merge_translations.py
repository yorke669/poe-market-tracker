#!/usr/bin/env python3
"""
合并所有中英文对照文件为一个文件
格式: { "en": "cn" }
"""
import json
from pathlib import Path
from collections import OrderedDict


def merge_translations(translations_dir: str, output_file: str):
    """
    合并所有对照文件
    
    Args:
        translations_dir: 对照文件目录
        output_file: 输出文件路径
    """
    translations_dir = Path(translations_dir)
    
    # 所有对照文件
    translation_files = [
        "filters_translations.json",
        "static_translations.json",
        "stats_translations.json",
        "items_translations.json"
    ]
    
    # 合并后的对照表
    merged = OrderedDict()
    
    # 统计信息
    stats = {
        "total": 0,
        "duplicates": 0,
        "files": {}
    }
    
    for filename in translation_files:
        file_path = translations_dir / filename
        
        if not file_path.exists():
            print(f"⚠️  文件不存在: {filename}")
            continue
        
        print(f"📖 处理: {filename}")
        
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        file_count = 0
        for key, value in data.items():
            en = value.get("en", "")
            cn = value.get("cn", "")
            
            if not en or not cn:
                continue
            
            # 检查是否已存在
            if en in merged:
                stats["duplicates"] += 1
                # 如果翻译不同,记录但不覆盖
                if merged[en] != cn:
                    print(f"   ⚠️  重复但翻译不同: {en}")
                    print(f"      旧: {merged[en]}")
                    print(f"      新: {cn}")
            else:
                merged[en] = cn
                file_count += 1
        
        stats["files"][filename] = file_count
        stats["total"] += file_count
        print(f"   ✅ 新增: {file_count} 条")
    
    # 保存合并后的文件
    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(merged, f, ensure_ascii=False, indent=2)
    
    # 打印统计信息
    print("\n" + "="*60)
    print("📊 合并统计")
    print("="*60)
    for filename, count in stats["files"].items():
        print(f"   {filename}: {count} 条")
    print(f"   总计: {stats['total']} 条")
    print(f"   重复: {stats['duplicates']} 条")
    print(f"\n✅ 已保存: {output_path}")
    
    return merged


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="合并中英文对照文件")
    parser.add_argument(
        "--input-dir",
        default="config/translations",
        help="对照文件目录"
    )
    parser.add_argument(
        "--output",
        default="config/translations/all_translations.json",
        help="输出文件路径"
    )
    
    args = parser.parse_args()
    
    merge_translations(args.input_dir, args.output)


if __name__ == "__main__":
    main()