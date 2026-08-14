#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""分析name字段对齐错误"""

import json
import os

CONFIG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'config')
ZH_EN_DIR = os.path.join(CONFIG_DIR, 'zh-en')
OUT_DIR = os.path.join(CONFIG_DIR, 'translations')

# 加载校准数据
with open(os.path.join(ZH_EN_DIR, 'item_name.json'), 'r', encoding='utf-8') as f:
    calibrated = json.load(f)

# 加载生成的翻译
with open(os.path.join(OUT_DIR, 'items_translations.json'), 'r', encoding='utf-8') as f:
    items = json.load(f)

# 找出name字段中不准确的条目
errors = []
total = 0
correct = 0

for key, entry in items.items():
    if entry.get('field') == 'name':
        en_name = entry['en']
        cn_name = entry['cn']
        
        if en_name in calibrated:
            total += 1
            expected_cn = calibrated[en_name]
            if cn_name == expected_cn:
                correct += 1
            else:
                errors.append({
                    'en': en_name,
                    'generated': cn_name,
                    'expected': expected_cn,
                    'group': entry.get('group', '')
                })

print(f"=== name字段对齐错误分析 ===")
print(f"总计: {total} 条")
print(f"正确: {correct} 条")
print(f"错误: {len(errors)} 条")
print(f"准确率: {correct/total*100:.1f}%")

if errors:
    print(f"\n=== 错误详情 (前50条) ===")
    for i, err in enumerate(errors[:50], 1):
        print(f"\n{i}. {err['en']}")
        print(f"   生成: {err['generated']}")
        print(f"   期望: {err['expected']}")
        print(f"   分组: {err['group']}")
    
    if len(errors) > 50:
        print(f"\n... 还有 {len(errors) - 50} 条错误未显示")

# 按分组统计错误
group_errors = {}
for err in errors:
    group = err['group']
    if group not in group_errors:
        group_errors[group] = 0
    group_errors[group] += 1

print(f"\n=== 按分组统计错误 ===")
for group, count in sorted(group_errors.items(), key=lambda x: x[1], reverse=True):
    print(f"  {group}: {count} 条")