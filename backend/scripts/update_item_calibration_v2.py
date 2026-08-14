#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""同步更新item.json校准数据（修复版）"""

import json
import os

ZH_EN_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'config', 'zh-en')

# 加载item.json
item_path = os.path.join(ZH_EN_DIR, 'item.json')
with open(item_path, 'r', encoding='utf-8') as f:
    item_data = json.load(f)

# 需要更新的条目（英文名称 -> 中文名称）
name_updates = {
    "Replica Dragonfang's Flight": "龙牙之翔【仿品】",
    "Brinerot Whalers": "布琳洛特捕鲸人",
    "Briskwrap": "荒途",
    "Corpsewalker": "灵盒行者",
    "Utula's Hunger": "尤图拉之贪噬",
    "Ulaman's Gaze": "乌拉曼的凝视",
    "Replica Midnight Bargain": "冥约【仿品】",
    "Replica Twyzel": "峡湾之星【仿品】",
    "Storm Cloud": "暴雨之弦",
    "The Tempest": "暴风雨",
    "Tidebreaker": "碎潮者",
    "Ikiaho's Promise": "伊基阿霍之诺言",
    "Dawnstrider": "黎明行者"
}

updated = 0
for en_full, cn_full in item_data.items():
    # 检查英文名称是否在更新列表中
    for en_name, cn_name in name_updates.items():
        if en_name in en_full:
            # 提取基础类型（最后一个词）
            en_parts = en_full.split()
            cn_parts = cn_full.split()
            
            if len(en_parts) > 1 and len(cn_parts) > 1:
                # 获取英文基础类型
                en_base_type = en_parts[-1]
                
                # 从中文中找到对应的基础类型
                # 假设中文格式是 "名称 基础类型"
                cn_base_type = ' '.join(cn_parts[1:])
                
                # 特殊处理：如果基础类型在名称中重复，只保留一次
                # 例如："仿品 冥约 召唤法杖" -> "冥约【仿品】 召唤法杖"
                if '仿品' in cn_full or 'Replica' in en_full:
                    # 仿品格式：名称【仿品】 基础类型
                    new_cn_full = cn_name + ' ' + cn_base_type
                else:
                    # 普通格式：名称 基础类型
                    new_cn_full = cn_name + ' ' + cn_base_type
                
                if new_cn_full != cn_full:
                    print(f"更新: {en_full}")
                    print(f"  旧值: {cn_full}")
                    print(f"  新值: {new_cn_full}")
                    item_data[en_full] = new_cn_full
                    updated += 1
            break

print(f"\n总计更新: {updated} 条")

# 保存
with open(item_path, 'w', encoding='utf-8') as f:
    json.dump(item_data, f, ensure_ascii=False, indent=2)

print(f"已保存到: {item_path}")