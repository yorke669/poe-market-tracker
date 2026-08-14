#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""更新item_name.json校准数据"""

import json
import os

ZH_EN_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'config', 'zh-en')

# 用户校准的翻译
calibrated_names = {
    "The Hungry Loop": "饥饿之环",
    "Ikiaho's Promise": "亚欧红古的照拂",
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
    "Tidebreaker": "碎潮者"
}

# 加载现有数据
name_path = os.path.join(ZH_EN_DIR, 'item_name.json')
with open(name_path, 'r', encoding='utf-8') as f:
    existing_data = json.load(f)

print(f"现有数据: {len(existing_data)} 条")

# 更新校准数据
updated = 0
added = 0
for en_name, cn_name in calibrated_names.items():
    if en_name in existing_data:
        if existing_data[en_name] != cn_name:
            print(f"更新: {en_name}")
            print(f"  旧值: {existing_data[en_name]}")
            print(f"  新值: {cn_name}")
            existing_data[en_name] = cn_name
            updated += 1
    else:
        print(f"新增: {en_name} -> {cn_name}")
        existing_data[en_name] = cn_name
        added += 1

# 保存更新后的数据
with open(name_path, 'w', encoding='utf-8') as f:
    json.dump(existing_data, f, ensure_ascii=False, indent=2)

print(f"\n更新完成:")
print(f"  更新: {updated} 条")
print(f"  新增: {added} 条")
print(f"  总计: {len(existing_data)} 条")