#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""精确更新item.json（只替换单条匹配的）"""

import json
import os

ZH_EN_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'config', 'zh-en')

# 加载item.json
item_path = os.path.join(ZH_EN_DIR, 'item.json')
with open(item_path, 'r', encoding='utf-8') as f:
    item_data = json.load(f)

# 需要更新的名称映射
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

# 先统计每个名称匹配到的条目数量
print("检查匹配数量...")
match_counts = {}
for en_name in name_updates.keys():
    count = 0
    for en_full in item_data.keys():
        if en_name in en_full:
            count += 1
    match_counts[en_name] = count

# 分类：单条匹配 vs 多条匹配
single_matches = {k: v for k, v in name_updates.items() if match_counts[k] == 1}
multi_matches = {k: v for k, v in name_updates.items() if match_counts[k] > 1}

print(f"\n单条匹配: {len(single_matches)} 个")
print(f"多条匹配: {len(multi_matches)} 个")

# 只更新单条匹配的
updated = 0
for en_full, cn_full in item_data.items():
    for en_name, new_cn_name in single_matches.items():
        if en_name in en_full:
            cn_parts = cn_full.split()
            if len(cn_parts) > 1:
                cn_base_type = cn_parts[-1]
                new_cn_full = new_cn_name + ' ' + cn_base_type
                
                if new_cn_full != cn_full:
                    print(f"\n更新: {en_full}")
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

# 列出多条匹配的条目
print("\n" + "="*60)
print("多条匹配，需要手动更新：")
print("="*60)

for en_name, cn_name in multi_matches.items():
    print(f"\n{en_name} -> {cn_name} (匹配到 {match_counts[en_name]} 条)")
    for en_full, cn_full in item_data.items():
        if en_name in en_full:
            print(f"  {en_full}")
            print(f"    当前: {cn_full}")