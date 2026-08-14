#!/usr/bin/env python3
"""
使用校准文件生成准确的中英文对照翻译
利用 item.json、item_name.json、item_base_type.json 建立准确对照
"""
import json
from pathlib import Path
from typing import Dict, Optional


class CalibratedTranslationGenerator:
    """使用校准文件的翻译生成器"""
    
    def __init__(self, zh_en_dir: str, en_dir: str, cn_dir: str, output_dir: str):
        self.zh_en_dir = Path(zh_en_dir)
        self.en_dir = Path(en_dir)
        self.cn_dir = Path(cn_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # 加载校准文件
        self.item_trans: Dict[str, str] = {}
        self.item_name_trans: Dict[str, str] = {}
        self.item_base_type_trans: Dict[str, str] = {}
        
        self._load_calibrated_files()
    
    def _load_calibrated_files(self):
        """加载校准文件"""
        print("📖 加载校准文件...")
        
        # 加载 item.json
        item_file = self.zh_en_dir / "item.json"
        if item_file.exists():
            with open(item_file, 'r', encoding='utf-8') as f:
                self.item_trans = json.load(f)
            print(f"   ✅ item.json: {len(self.item_trans)} 条")
        
        # 加载 item_name.json
        item_name_file = self.zh_en_dir / "item_name.json"
        if item_name_file.exists():
            with open(item_name_file, 'r', encoding='utf-8') as f:
                self.item_name_trans = json.load(f)
            print(f"   ✅ item_name.json: {len(self.item_name_trans)} 条")
        
        # 加载 item_base_type.json
        item_base_type_file = self.zh_en_dir / "item_base_type.json"
        if item_base_type_file.exists():
            with open(item_base_type_file, 'r', encoding='utf-8') as f:
                self.item_base_type_trans = json.load(f)
            print(f"   ✅ item_base_type.json: {len(self.item_base_type_trans)} 条")
    
    def load_json(self, file_path: Path) -> dict:
        """加载JSON文件"""
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def save_json(self, data: dict, output_file: str):
        """保存JSON文件"""
        output_path = self.output_dir / output_file
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"✅ 已保存: {output_path}")
        print(f"   共 {len(data)} 条对照记录")
    
    def process_items_with_calibration(self) -> dict:
        """
        使用校准文件处理 items.json
        建立准确的 type、text、name 对照
        """
        print("\n" + "="*60)
        print("处理 items.json (使用校准文件)")
        print("="*60)
        
        en_data = self.load_json(self.en_dir / "items.json")
        cn_data = self.load_json(self.cn_dir / "items.json")
        
        translations = {}
        
        # 统计
        type_count = 0
        text_count = 0
        name_count = 0
        label_count = 0
        
        # 创建ID到分组的映射
        en_group_map = {g.get("id"): g for g in en_data.get("result", [])}
        cn_group_map = {g.get("id"): g for g in cn_data.get("result", [])}
        
        # 找出共有的分组ID
        common_ids = set(en_group_map.keys()) & set(cn_group_map.keys())
        
        print(f"📊 共有分组: {len(common_ids)} 个")
        
        # 处理每个分组
        for group_id in sorted(common_ids):
            en_group = en_group_map[group_id]
            cn_group = cn_group_map[group_id]
            
            # 处理 label
            if "label" in en_group and "label" in cn_group:
                key = f"label:{en_group['label']}"
                if key not in translations:
                    translations[key] = {
                        "field": "label",
                        "en": en_group["label"],
                        "cn": cn_group["label"]
                    }
                    label_count += 1
            
            # 处理 entries
            en_entries = en_group.get("entries", [])
            cn_entries = cn_group.get("entries", [])
            
            for en_entry in en_entries:
                en_type = en_entry.get("type", "")
                en_text = en_entry.get("text", "")
                en_name = en_entry.get("name", "")
                
                # 1. 匹配 type 字段(使用 item_base_type.json)
                if en_type:
                    cn_type = self.item_base_type_trans.get(en_type)
                    if cn_type:
                        key = f"type:{en_type}"
                        if key not in translations:
                            translations[key] = {
                                "field": "type",
                                "en": en_type,
                                "cn": cn_type
                            }
                            type_count += 1
                
                # 2. 匹配 name 字段(使用 item_name.json)
                if en_name:
                    cn_name = self.item_name_trans.get(en_name)
                    if cn_name:
                        key = f"name:{en_name}"
                        if key not in translations:
                            translations[key] = {
                                "field": "name",
                                "en": en_name,
                                "cn": cn_name
                            }
                            name_count += 1
                
                # 3. 匹配 text 字段(使用 item.json 或组合匹配)
                if en_text:
                    # 先尝试完整匹配
                    cn_text = self.item_trans.get(en_text)
                    
                    if cn_text:
                        key = f"text:{en_text}"
                        if key not in translations:
                            translations[key] = {
                                "field": "text",
                                "en": en_text,
                                "cn": cn_text
                            }
                            text_count += 1
                    else:
                        # 尝试组合匹配: name + type
                        if en_name and en_type:
                            cn_name = self.item_name_trans.get(en_name)
                            cn_type = self.item_base_type_trans.get(en_type)
                            
                            if cn_name and cn_type:
                                # 组合翻译
                                combined_cn_text = f"{cn_name} {cn_type}"
                                key = f"text:{en_text}"
                                if key not in translations:
                                    translations[key] = {
                                        "field": "text",
                                        "en": en_text,
                                        "cn": combined_cn_text,
                                        "combined": True
                                    }
                                    text_count += 1
        
        print(f"\n📊 对照统计:")
        print(f"   label: {label_count} 条")
        print(f"   type: {type_count} 条")
        print(f"   name: {name_count} 条")
        print(f"   text: {text_count} 条")
        print(f"   总计: {len(translations)} 条")
        
        return translations
    
    def generate_all(self):
        """生成所有对照文件"""
        print("\n" + "="*60)
        print("开始生成中英文对照文件(使用校准文件)")
        print("="*60)
        
        # 处理 items.json
        items_trans = self.process_items_with_calibration()
        self.save_json(items_trans, "items_translations_calibrated.json")
        
        print("\n" + "="*60)
        print("✅ 所有对照文件生成完成!")
        print("="*60)


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="使用校准文件生成中英文对照翻译")
    parser.add_argument(
        "--zh-en-dir",
        default="config/zh-en",
        help="校准文件目录"
    )
    parser.add_argument(
        "--en-dir",
        default="config/poe_en_api",
        help="英文数据目录"
    )
    parser.add_argument(
        "--cn-dir",
        default="config/poe_cn_api",
        help="中文数据目录"
    )
    parser.add_argument(
        "--output-dir",
        default="config/translations",
        help="输出目录"
    )
    
    args = parser.parse_args()
    
    generator = CalibratedTranslationGenerator(
        zh_en_dir=args.zh_en_dir,
        en_dir=args.en_dir,
        cn_dir=args.cn_dir,
        output_dir=args.output_dir
    )
    
    generator.generate_all()


if __name__ == "__main__":
    main()