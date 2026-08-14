#!/usr/bin/env python3
"""
使用 all_translations.json 对 item_data 目录下的 YAML 文件进行中文补齐
忽略大小写匹配
"""
import json
import yaml
from pathlib import Path
from typing import Dict, Optional


class TranslationCompleter:
    """中文翻译补齐器"""
    
    def __init__(self, translations_file: str, item_data_dir: str):
        self.translations_file = Path(translations_file)
        self.item_data_dir = Path(item_data_dir)
        
        # 加载翻译对照表
        self.translations: Dict[str, str] = {}
        self.translations_lower: Dict[str, str] = {}
        self._load_translations()
    
    def _load_translations(self):
        """加载翻译对照表"""
        print(f"📖 加载翻译对照表: {self.translations_file}")
        
        with open(self.translations_file, 'r', encoding='utf-8') as f:
            self.translations = json.load(f)
        
        # 创建小写版本的映射(用于忽略大小写匹配)
        self.translations_lower = {
            en.lower(): cn
            for en, cn in self.translations.items()
        }
        
        print(f"   ✅ 加载完成: {len(self.translations)} 条对照记录")
    
    def find_translation(self, en_text: str) -> Optional[str]:
        """
        查找英文对应的中文翻译(忽略大小写)
        特殊处理 Foulborn 前缀
        
        Args:
            en_text: 英文文本
            
        Returns:
            中文翻译,如果未找到返回 None
        """
        if not en_text:
            return None
        
        # 先尝试精确匹配
        if en_text in self.translations:
            return self.translations[en_text]
        
        # 再尝试忽略大小写匹配
        en_lower = en_text.lower()
        if en_lower in self.translations_lower:
            return self.translations_lower[en_lower]
        
        # 特殊处理 Foulborn 前缀
        if en_text.startswith("Foulborn "):
            # 去掉 Foulborn 前缀
            base_name = en_text[9:]  # "Foulborn " 长度为 9
            
            # 尝试匹配基础名称
            base_cn = None
            if base_name in self.translations:
                base_cn = self.translations[base_name]
            elif base_name.lower() in self.translations_lower:
                base_cn = self.translations_lower[base_name.lower()]
            
            if base_cn:
                return f"秽生 {base_cn}"
        
        return None
    
    def process_yaml_file(self, yaml_file: Path) -> dict:
        """
        处理单个 YAML 文件
        
        Args:
            yaml_file: YAML 文件路径
            
        Returns:
            处理统计信息
        """
        stats = {
            "file": yaml_file.name,
            "total": 0,
            "name_completed": 0,
            "name_not_found": 0,
            "type_completed": 0,
            "type_not_found": 0,
            "updated": False
        }
        
        print(f"\n📄 处理: {yaml_file.name}")
        
        # 读取 YAML 文件
        with open(yaml_file, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)
        
        if not data or 'items' not in data:
            print(f"   ⚠️  文件格式错误或无数据")
            return stats
        
        items = data.get('items', [])
        stats["total"] = len(items)
        
        for item in items:
            # 补齐 name_cn
            name_en = item.get('name_en', '')
            if name_en:
                name_translation = self.find_translation(name_en)
                if name_translation:
                    item['name_cn'] = name_translation
                    stats["name_completed"] += 1
                    stats["updated"] = True
                else:
                    stats["name_not_found"] += 1
            
            # 补齐 item_type_cn
            item_type_en = item.get('item_type_en', '')
            if item_type_en:
                type_translation = self.find_translation(item_type_en)
                if type_translation:
                    item['item_type_cn'] = type_translation
                    stats["type_completed"] += 1
                    stats["updated"] = True
                else:
                    stats["type_not_found"] += 1
        
        # 如果有更新,保存文件
        if stats["updated"]:
            with open(yaml_file, 'w', encoding='utf-8') as f:
                yaml.dump(data, f, allow_unicode=True, default_flow_style=False, sort_keys=False)
            print(f"   💾 已保存")
            print(f"   ✅ name_cn 补齐: {stats['name_completed']} 条")
            print(f"   ✅ item_type_cn 补齐: {stats['type_completed']} 条")
        
        return stats
    
    def process_all_yaml_files(self, single_file: str = None):
        """处理所有 YAML 文件或单个文件"""
        print("\n" + "="*60)
        print("开始处理 item_data 目录下的 YAML 文件")
        print("="*60)
        
        yaml_files = list(self.item_data_dir.glob("*.yaml"))
        
        # 如果指定了单个文件,只处理该文件
        if single_file:
            single_path = Path(single_file)
            if not single_path.is_absolute():
                single_path = self.item_data_dir / single_path
            
            if single_path.exists():
                yaml_files = [single_path]
                print(f"\n📂 只处理: {single_path.name}")
            else:
                print(f"❌ 文件不存在: {single_path}")
                return [], {}
        else:
            print(f"\n📂 找到 {len(yaml_files)} 个 YAML 文件")
        
        all_stats = []
        total_stats = {
            "files": 0,
            "total": 0,
            "name_completed": 0,
            "name_not_found": 0,
            "type_completed": 0,
            "type_not_found": 0,
            "updated_files": 0
        }
        
        for yaml_file in sorted(yaml_files):
            stats = self.process_yaml_file(yaml_file)
            all_stats.append(stats)
            
            total_stats["files"] += 1
            total_stats["total"] += stats["total"]
            total_stats["name_completed"] += stats["name_completed"]
            total_stats["name_not_found"] += stats["name_not_found"]
            total_stats["type_completed"] += stats["type_completed"]
            total_stats["type_not_found"] += stats["type_not_found"]
            if stats["updated"]:
                total_stats["updated_files"] += 1
        
        # 打印总结
        print("\n" + "="*60)
        print("📊 处理统计")
        print("="*60)
        print(f"处理文件: {total_stats['files']} 个")
        print(f"更新文件: {total_stats['updated_files']} 个")
        print(f"总物品数: {total_stats['total']} 个")
        print(f"\nname_cn 补齐:")
        print(f"  补齐翻译: {total_stats['name_completed']} 个")
        print(f"  未找到翻译: {total_stats['name_not_found']} 个")
        print(f"\nitem_type_cn 补齐:")
        print(f"  补齐翻译: {total_stats['type_completed']} 个")
        print(f"  未找到翻译: {total_stats['type_not_found']} 个")
        
        return all_stats, total_stats


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="补齐 YAML 文件中的中文翻译")
    parser.add_argument(
        "--translations",
        default="config/translations/all_translations.json",
        help="翻译对照文件路径"
    )
    parser.add_argument(
        "--item-data",
        default="config/item_data",
        help="item_data 目录路径"
    )
    parser.add_argument(
        "--file",
        default=None,
        help="只处理指定的 YAML 文件(相对或绝对路径)"
    )
    
    args = parser.parse_args()
    
    completer = TranslationCompleter(
        translations_file=args.translations,
        item_data_dir=args.item_data
    )
    
    completer.process_all_yaml_files(single_file=args.file)


if __name__ == "__main__":
    main()