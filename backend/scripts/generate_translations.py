#!/usr/bin/env python3
"""
生成中英文对照翻译文件
支持测试模式和全量执行
"""
import json
from pathlib import Path
from typing import Any


class TranslationGenerator:
    """中英文对照生成器"""
    
    def __init__(self, en_dir: str, cn_dir: str, output_dir: str):
        self.en_dir = Path(en_dir)
        self.cn_dir = Path(cn_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # 额外的翻译数据(硬编码)
        self.extra_translations = {
            # Cluster Jewel 词缀
            "6% increased Mana Reservation Efficiency of Skills": "技能的魔力保留效能提高 6%",
            "12% increased Damage with Two Handed Weapons": "双手武器的攻击伤害提高 12%",
            "Minions deal 10% increased Damage": "召唤生物的伤害提高 10%",
            "12% increased Chaos Damage": "混沌伤害提高 12%",
            "12% increased Fire Damage": "火焰伤害提高 12%",
            "12% increased Chaos Damage over Time": "持续混沌伤害提高 12%",
            "12% increased Physical Damage": "持续冰霜伤害提高 12%",
            "12% increased Cold Damage": "冰霜伤害提高 12%",
            "12% increased Damage with Bows, 12% increased Damage Over Time with Bow Skills": "弓类伤害提高 12%\n弓类技能的持续伤害效果提高 12%",
            "12% increased Lightning Damage": "闪电伤害提高 12%",
            "10% increased Spell Damage": "爪类攻击造成的击中和异常状态伤害提高 12%\n匕首攻击造成的击中和异常状态伤害提高 12%",
            "Staff Attacks deal 12% increased Damage with Hits and Ailments, Mace or Sceptre Attacks deal 12% increased Damage with Hits and Ailments": "长杖攻击造成的击中和异常状态伤害提高 12%\n锤类或短杖攻击造成的击中和异常状态伤害提高 12%",
            "12% increased Trap Damage, 12% increased Mine Damage": "陷阱伤害提高 12%\n地雷伤害提高 12%",
            "12% increased Attack Damage while holding a Shield": "持盾牌时造成的攻击伤害提高 12%",
            "Wand Attacks deal 12% increased Damage with Hits and Ailments": "法杖攻击造成的击中和异常状态伤害提高 12%",
            "10% increased Life Recovery from Flasks, 10% increased Mana Recovery from Flasks": "药剂给予的生命恢复提高 10%\n药剂给予的魔力恢复提高 10%",
            "10% increased Damage while affected by a Herald": "受捷影响时，伤害提高 10%",
            "Axe Attacks deal 12% increased Damage with Hits and Ailments, Sword Attacks deal 12% increased Damage with Hits and Ailments": "斧类攻击造成的击中和异常状态伤害提高 12%\n剑类攻击造成的击中和异常状态伤害提高 12%",
            "10% increased Area Damage": "范围伤害提高 10%",
            "10% increased Elemental Damage": "物理伤害提高 12%",
            "15% increased Critical Strike Chance": "暴击率提高 15%",
            "6% increased maximum Mana": "魔力上限提高 6%",
            "6% increased Flask Effect Duration": "药剂效果的持续时间延长 6%",
            "Minions have 12% increased maximum Life": "召唤生物的最大生命提高 12%",
            "12% increased Attack Damage while Dual Wielding": "攻击伤害在双持武器时提高 12%",
            "10% increased Projectile Damage": "投射物伤害提高 10%",
            "12% increased Totem Damage": "图腾伤害提高 12%",
            "12% increased Physical Damage over Time": "持续物理伤害提高 12%",
            "15% increased Armour": "该装备的护甲提高 15%",
            "10% increased Attack Damage": "攻击伤害提高 10%",
            "Claw Attacks deal 12% increased Damage with Hits and Ailments, Dagger Attacks deal 12% increased Damage with Hits and Ailments": "爪攻击击中和异常状态伤害提高 12%，匕首攻击击中和异常状态伤害提高 12%",
            "12% increased Burning Damage": "燃烧伤害提高 12%",
            "+2% Chance to Block Attack Damage": "+2% 攻击伤害格挡几率",
            "6% increased maximum Energy Shield": "能量护盾上限提高 6%",
            "Exerted Attacks deal 20% increased Damage": "增助攻击的伤害提高 20%",
            "+12% to Chaos Resistance": "+12% 混沌抗性",
            "Channelling Skills deal 12% increased Damage": "持续吟唱技能伤害提高 12%",
            "Minions deal 10% increased Damage while you are affected by a Herald": "你受捷影响时，召唤生物的伤害提高 10%",
            "12% increased Brand Damage": "烙印伤害提高 12%",
            "+4% chance to Suppress Spell Damage": "法术伤害压制率 +4%",
            "4% increased maximum Life": "生命上限提高 4%",
            "2% Chance to Block Spell Damage": "2% 法术伤害格挡几率",
            "+15% to Cold Resistance": "+15% 冰霜抗性",
            "+15% to Fire Resistance": "+15% 火焰抗性",
            "15% increased Evasion Rating": "该装备的闪避值提高 15%",
            "+15% to Lightning Resistance": "+15% 闪电抗性",
            "2% increased Effect of your Curses": "你所施放诅咒的效果提高 2%",
            "10% increased Damage over Time": "持续伤害提高 10%",
            "12% increased Cold Damage over Time": "非伤害型异常状态效果提高 10%",
            "10% increased Effect of Non-Damaging Ailments": "你技能的非诅咒类光环效果提高 3%",
            
            # Item Type 翻译
            "AllflameEmber": "不灭余烬",
            "Artifact": "神器",
            "Astrolabe": "星盘",
            "BaseType": "基底类型",
            "Beast": "野兽",
            "BlightedMap": "腐化地图",
            "BlightRavagedMap": "枯疫地图",
            "ClusterJewel": "星团珠宝",
            "Currency": "通货",
            "DeliriumOrb": "谵妄球",
            "DivinationCard": "命运卡",
            "Ducat": "纪念币",
            "EnshroudingCrystal": "雾魇宝珠",
            "Essence": "精华",
            "Flask": "药水",
            "ForbiddenJewel": "禁忌珠宝",
            "Fossil": "化石",
            "Fragment": "碎片",
            "IncursionTemple": "阿尔瓦神庙",
            "Invitation": "贤主之邀",
            "Map": "地图",
            "Oil": "油",
            "Omen": "预兆",
            "Resonator": "共振器",
            "Runegraft": "嵌板",
            "Scarab": "圣甲虫",
            "SkillGem": "技能宝石",
            "Tattoo": "纹身",
            "UniqueAccessory": "暗金饰品",
            "UniqueArmour": "暗金护甲",
            "UniqueFlask": "暗金药水",
            "UniqueJewel": "暗金珠宝",
            "UniqueMap": "暗金地图",
            "UniqueRelic": "暗金遗物",
            "UniqueTincture": "暗金酊剂",
            "UniqueWeapon": "暗金武器",
            "ValdoMap": "瓦尔多地图",
            "Vial": "魔瓶",
            "Wombgift": "孕育赠礼",
            "DjinnCoin": "硬币"
        }
    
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
    
    def process_filters(self, test_mode: bool = False) -> dict:
        """
        处理 filters.json
        使用 ID 关联,递归处理嵌套结构
        """
        print("\n" + "="*60)
        print("处理 filters.json (ID关联)")
        print("="*60)
        
        en_data = self.load_json(self.en_dir / "filters.json")
        cn_data = self.load_json(self.cn_dir / "filters.json")
        
        translations = {}
        
        def process_filter_group(en_group: dict, cn_group: dict, path: str = ""):
            """递归处理过滤器组"""
            group_id = en_group.get("id", "")
            current_path = f"{path}.{group_id}" if path else group_id
            
            # 处理 title
            if "title" in en_group and "title" in cn_group:
                key = f"{current_path}.title"
                translations[key] = {
                    "id": group_id,
                    "field": "title",
                    "en": en_group["title"],
                    "cn": cn_group["title"]
                }
            
            # 处理 filters 数组
            if "filters" in en_group and "filters" in cn_group:
                en_filters = en_group["filters"]
                cn_filters = cn_group["filters"]
                
                # 创建ID到中文过滤器的映射
                cn_filter_map = {f.get("id"): f for f in cn_filters}
                
                for en_filter in en_filters:
                    filter_id = en_filter.get("id")
                    if not filter_id:
                        continue
                    
                    cn_filter = cn_filter_map.get(filter_id)
                    if not cn_filter:
                        print(f"⚠️  未找到中文对照: {filter_id}")
                        continue
                    
                    filter_path = f"{current_path}.{filter_id}"
                    
                    # 处理 text 字段
                    if "text" in en_filter and "text" in cn_filter:
                        translations[filter_path] = {
                            "id": filter_id,
                            "field": "text",
                            "en": en_filter["text"],
                            "cn": cn_filter["text"]
                        }
                    
                    # 处理 tip 字段
                    if "tip" in en_filter and "tip" in cn_filter:
                        translations[f"{filter_path}.tip"] = {
                            "id": filter_id,
                            "field": "tip",
                            "en": en_filter["tip"],
                            "cn": cn_filter["tip"]
                        }
                    
                    # 处理 option.options
                    if "option" in en_filter and "option" in cn_filter:
                        en_options = en_filter["option"].get("options", [])
                        cn_options = cn_filter["option"].get("options", [])
                        
                        # 创建ID到中文选项的映射
                        cn_option_map = {o.get("id"): o for o in cn_options}
                        
                        for en_opt in en_options:
                            opt_id = en_opt.get("id")
                            cn_opt = cn_option_map.get(opt_id)
                            
                            if cn_opt and "text" in en_opt and "text" in cn_opt:
                                opt_key = f"{filter_path}.option.{opt_id if opt_id else 'null'}"
                                translations[opt_key] = {
                                    "id": filter_id,
                                    "option_id": opt_id,
                                    "field": "option.text",
                                    "en": en_opt["text"],
                                    "cn": cn_opt["text"]
                                }
        
        # 处理所有过滤器组
        en_result = en_data.get("result", [])
        cn_result = cn_data.get("result", [])
        
        cn_group_map = {g.get("id"): g for g in cn_result}
        
        for en_group in en_result:
            group_id = en_group.get("id")
            cn_group = cn_group_map.get(group_id)
            if cn_group:
                process_filter_group(en_group, cn_group)
        
        return translations
    
    def process_static(self, test_mode: bool = False) -> dict:
        """
        处理 static.json
        使用 ID 关联,处理 entries 数组
        """
        print("\n" + "="*60)
        print("处理 static.json (ID关联)")
        print("="*60)
        
        en_data = self.load_json(self.en_dir / "static.json")
        cn_data = self.load_json(self.cn_dir / "static.json")
        
        translations = {}
        
        en_result = en_data.get("result", [])
        cn_result = cn_data.get("result", [])
        
        # 创建ID到中文分组的映射
        cn_group_map = {g.get("id"): g for g in cn_result}
        
        for en_group in en_result:
            group_id = en_group.get("id")
            cn_group = cn_group_map.get(group_id)
            
            if not cn_group:
                print(f"⚠️  未找到中文分组: {group_id}")
                continue
            
            # 处理 label
            if "label" in en_group and "label" in cn_group:
                translations[f"{group_id}.label"] = {
                    "id": group_id,
                    "field": "label",
                    "en": en_group["label"],
                    "cn": cn_group["label"]
                }
            
            # 处理 entries
            en_entries = en_group.get("entries", [])
            cn_entries = cn_group.get("entries", [])
            
            # 创建ID到中文条目的映射
            cn_entry_map = {e.get("id"): e for e in cn_entries}
            
            for en_entry in en_entries:
                entry_id = en_entry.get("id")
                cn_entry = cn_entry_map.get(entry_id)
                
                if not cn_entry:
                    print(f"⚠️  未找到中文条目: {group_id}.{entry_id}")
                    continue
                
                entry_key = f"{group_id}.{entry_id}"
                
                # 处理 text
                if "text" in en_entry and "text" in cn_entry:
                    translations[entry_key] = {
                        "id": entry_id,
                        "group": group_id,
                        "field": "text",
                        "en": en_entry["text"],
                        "cn": cn_entry["text"]
                    }
                
                # 测试模式只处理前5个分组的前5个条目
                if test_mode and len(translations) >= 10:
                    break
            
            if test_mode and len(translations) >= 10:
                break
        
        return translations
    
    def process_stats(self, test_mode: bool = False) -> dict:
        """
        处理 stats.json
        使用 ID 关联,处理 entries 数组
        """
        print("\n" + "="*60)
        print("处理 stats.json (ID关联)")
        print("="*60)
        
        en_data = self.load_json(self.en_dir / "stats.json")
        cn_data = self.load_json(self.cn_dir / "stats.json")
        
        translations = {}
        
        en_result = en_data.get("result", [])
        cn_result = cn_data.get("result", [])
        
        # 创建ID到中文分组的映射
        cn_group_map = {g.get("id"): g for g in cn_result}
        
        for en_group in en_result:
            group_id = en_group.get("id")
            cn_group = cn_group_map.get(group_id)
            
            if not cn_group:
                print(f"⚠️  未找到中文分组: {group_id}")
                continue
            
            # 处理 label
            if "label" in en_group and "label" in cn_group:
                translations[f"{group_id}.label"] = {
                    "id": group_id,
                    "field": "label",
                    "en": en_group["label"],
                    "cn": cn_group["label"]
                }
            
            # 处理 entries
            en_entries = en_group.get("entries", [])
            cn_entries = cn_group.get("entries", [])
            
            # 创建ID到中文条目的映射
            cn_entry_map = {e.get("id"): e for e in cn_entries}
            
            for en_entry in en_entries:
                entry_id = en_entry.get("id")
                cn_entry = cn_entry_map.get(entry_id)
                
                if not cn_entry:
                    print(f"⚠️  未找到中文条目: {group_id}.{entry_id}")
                    continue
                
                entry_key = f"{group_id}.{entry_id}"
                
                # 处理 text
                if "text" in en_entry and "text" in cn_entry:
                    translations[entry_key] = {
                        "id": entry_id,
                        "group": group_id,
                        "field": "text",
                        "en": en_entry["text"],
                        "cn": cn_entry["text"]
                    }
                
                # 测试模式只处理前10条
                if test_mode and len(translations) >= 10:
                    break
            
            if test_mode and len(translations) >= 10:
                break
        
        return translations
    
    def process_items(self, test_mode: bool = False) -> dict:
        """
        处理 items.json
        使用索引关联,但记录 type、text、name 三个字段
        注意:索引关联可能不准确,需要人工审核
        """
        print("\n" + "="*60)
        print("处理 items.json (索引关联)")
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
        en_only_ids = set(en_group_map.keys()) - set(cn_group_map.keys())
        cn_only_ids = set(cn_group_map.keys()) - set(en_group_map.keys())
        
        print(f"📊 分组统计:")
        print(f"   共有分组: {len(common_ids)} 个")
        print(f"   英文独有: {len(en_only_ids)} 个 - {sorted(en_only_ids)}")
        print(f"   中文独有: {len(cn_only_ids)} 个 - {sorted(cn_only_ids)}")
        
        # 只处理共有的分组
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
            
            # 验证条目数量
            if len(en_entries) != len(cn_entries):
                print(f"⚠️  条目数量不一致 ({group_id}): EN={len(en_entries)}, CN={len(cn_entries)}")
            
            # 使用索引关联
            for entry_idx, (en_entry, cn_entry) in enumerate(zip(en_entries, cn_entries)):
                # 处理 type 字段
                en_type = en_entry.get("type", "")
                cn_type = cn_entry.get("type", "")
                if en_type and cn_type:
                    key = f"type:{en_type}"
                    if key not in translations:
                        translations[key] = {
                            "field": "type",
                            "en": en_type,
                            "cn": cn_type
                        }
                        type_count += 1
                
                # 处理 text 字段
                en_text = en_entry.get("text", "")
                cn_text = cn_entry.get("text", "")
                if en_text and cn_text:
                    key = f"text:{en_text}"
                    if key not in translations:
                        translations[key] = {
                            "field": "text",
                            "en": en_text,
                            "cn": cn_text
                        }
                        text_count += 1
                
                # 处理 name 字段
                en_name = en_entry.get("name", "")
                cn_name = cn_entry.get("name", "")
                if en_name and cn_name:
                    key = f"name:{en_name}"
                    if key not in translations:
                        translations[key] = {
                            "field": "name",
                            "en": en_name,
                            "cn": cn_name
                        }
                        name_count += 1
                
                # 测试模式只处理前10条
                if test_mode and len(translations) >= 10:
                    break
            
            if test_mode and len(translations) >= 10:
                break
        
        print(f"\n📊 对照统计:")
        print(f"   label: {label_count} 条")
        print(f"   type: {type_count} 条")
        print(f"   text: {text_count} 条")
        print(f"   name: {name_count} 条")
        print(f"   总计: {len(translations)} 条")
        
        if name_count == 0:
            print(f"\n⚠️  警告: name 字段未被提取,请检查数据")
        
        print(f"\n⚠️  警告: 索引关联可能不准确,建议人工审核")
        
        return translations
    
    def generate_all(self, test_mode: bool = False):
        """生成所有对照文件"""
        print("\n" + "="*60)
        print(f"开始生成中英文对照文件 {'(测试模式)' if test_mode else '(全量模式)'}")
        print("="*60)
        
        # 处理 filters.json
        filters_trans = self.process_filters(test_mode)
        self.save_json(filters_trans, "filters_translations.json")
        
        # 处理 static.json
        static_trans = self.process_static(test_mode)
        self.save_json(static_trans, "static_translations.json")
        
        # 处理 stats.json
        stats_trans = self.process_stats(test_mode)
        self.save_json(stats_trans, "stats_translations.json")
        
        # 处理 items.json
        items_trans = self.process_items(test_mode)
        self.save_json(items_trans, "items_translations.json")
        
        # 合并额外的翻译数据
        print("\n" + "="*60)
        print("合并额外的翻译数据")
        print("="*60)
        
        extra_count = 0
        for en, cn in self.extra_translations.items():
            # 添加到 items_translations
            key = f"extra:{en}"
            if key not in items_trans:
                items_trans[key] = {
                    "field": "extra",
                    "en": en,
                    "cn": cn
                }
                extra_count += 1
        
        # 保存更新后的 items_translations
        self.save_json(items_trans, "items_translations.json")
        
        print(f"✅ 新增额外翻译: {extra_count} 条")
        
        print("\n" + "="*60)
        print("✅ 所有对照文件生成完成!")
        print("="*60)


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="生成中英文对照翻译文件")
    parser.add_argument("--test", action="store_true", help="测试模式,只处理少量数据")
    parser.add_argument("--en-dir", default="config/poe_en_api", help="英文数据目录")
    parser.add_argument("--cn-dir", default="config/poe_cn_api", help="中文数据目录")
    parser.add_argument("--output-dir", default="config/translations", help="输出目录")
    
    args = parser.parse_args()
    
    generator = TranslationGenerator(
        en_dir=args.en_dir,
        cn_dir=args.cn_dir,
        output_dir=args.output_dir
    )
    
    generator.generate_all(test_mode=args.test)


if __name__ == "__main__":
    main()