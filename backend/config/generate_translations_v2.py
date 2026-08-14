#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成 POE 中英文对照文件 v2
- static.json: 按 id 匹配
- stats.json: 按 id 匹配
- items.json: 多锚点分段对齐
  锚点来源：
  1. static.json 中已知的通货对照（仅currency分组）
  2. 有 disc 的物品（disc值+序号匹配，数量一致时）
  3. 独特物品（有name，通过type映射+序号匹配）
  锚点之间普通物品按顺序对齐
"""

import json
import os
from collections import Counter

CONFIG_DIR = os.path.dirname(os.path.abspath(__file__))
EN_DIR = os.path.join(CONFIG_DIR, 'poe_en_api')
CN_DIR = os.path.join(CONFIG_DIR, 'poe_cn_api')
OUT_DIR = os.path.join(CONFIG_DIR, 'translations')

os.makedirs(OUT_DIR, exist_ok=True)


def load_json(path):
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


def save_json(data, path):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"  已保存: {path} ({len(data)} 条)")


def get_signature(e):
    return (1 if 'name' in e else 0, 1 if 'text' in e else 0, e.get('disc', ''))


# ============================================================
# 1. static.json: 按 id 匹配
# ============================================================
def generate_static():
    print("\n=== 生成 static_translations.json ===")
    en = load_json(os.path.join(EN_DIR, 'static.json'))
    cn = load_json(os.path.join(CN_DIR, 'static.json'))

    en_groups = {g['id']: g for g in en['result']}
    cn_groups = {g['id']: g for g in cn['result']}

    result = {}
    for gid, en_group in en_groups.items():
        if gid not in cn_groups:
            continue
        cn_group = cn_groups[gid]

        en_label = en_group.get('label', '')
        cn_label = cn_group.get('label', '')
        if en_label and cn_label:
            result[f"{gid}.label"] = {'id': gid, 'group': gid, 'field': 'label', 'en': en_label, 'cn': cn_label}

        en_entries = {e['id']: e for e in en_group['entries'] if 'id' in e}
        cn_entries = {e['id']: e for e in cn_group['entries'] if 'id' in e}

        for eid, en_entry in en_entries.items():
            if eid in cn_entries:
                en_text = en_entry.get('text', '')
                cn_text = cn_entries[eid].get('text', '')
                if en_text and cn_text:
                    result[f"{gid}.{eid}"] = {'id': eid, 'group': gid, 'field': 'text', 'en': en_text, 'cn': cn_text}

    save_json(result, os.path.join(OUT_DIR, 'static_translations.json'))
    return result


# ============================================================
# 2. stats.json: 按 id 匹配
# ============================================================
def generate_stats():
    print("\n=== 生成 stats_translations.json ===")
    en = load_json(os.path.join(EN_DIR, 'stats.json'))
    cn = load_json(os.path.join(CN_DIR, 'stats.json'))

    en_groups = {g['id']: g for g in en['result']}
    cn_groups = {g['id']: g for g in cn['result']}

    result = {}
    for gid, en_group in en_groups.items():
        if gid not in cn_groups:
            continue
        cn_group = cn_groups[gid]

        en_label = en_group.get('label', '')
        cn_label = cn_group.get('label', '')
        if en_label and cn_label:
            result[f"{gid}.label"] = {'id': gid, 'group': gid, 'field': 'label', 'en': en_label, 'cn': cn_label}

        en_entries = {e['id']: e for e in en_group['entries'] if 'id' in e}
        cn_entries = {e['id']: e for e in cn_group['entries'] if 'id' in e}

        for eid, en_entry in en_entries.items():
            if eid in cn_entries:
                en_text = en_entry.get('text', '')
                cn_text = cn_entries[eid].get('text', '')
                if en_text and cn_text:
                    result[f"{gid}.{eid}"] = {'id': eid, 'group': gid, 'field': 'text', 'en': en_text, 'cn': cn_text}

    save_json(result, os.path.join(OUT_DIR, 'stats_translations.json'))
    return result


# ============================================================
# 3. items.json: 多锚点分段对齐
# ============================================================
def align_entries(en_entries, cn_entries, extra_anchors=None):
    """
    多锚点分段对齐
    extra_anchors: [(en_pos, cn_pos), ...] 额外锚点
    返回: {en_pos: cn_pos}
    """
    if extra_anchors is None:
        extra_anchors = []

    # 锚点1: 有 disc 的物品，用 (disc, 序号) 匹配（仅当该disc数量在两边一致时）
    en_disc_count = Counter(e.get('disc', '') for e in en_entries if e.get('disc'))
    cn_disc_count = Counter(e.get('disc', '') for e in cn_entries if e.get('disc'))
    common_discs = {d for d in en_disc_count if en_disc_count[d] == cn_disc_count.get(d, 0)}

    disc_anchors = []
    en_disc_idx = {}
    cn_disc_idx = {}
    for i, e in enumerate(en_entries):
        d = e.get('disc')
        if d and d in common_discs:
            idx = en_disc_idx.get(d, 0)
            en_disc_idx[d] = idx + 1
            en_disc_pos = (d, idx)
    # 重新遍历建立映射
    en_disc_map = {}
    cn_disc_map = {}
    en_disc_idx = {}
    cn_disc_idx = {}
    for i, e in enumerate(en_entries):
        d = e.get('disc')
        if d and d in common_discs:
            idx = en_disc_idx.get(d, 0)
            en_disc_idx[d] = idx + 1
            en_disc_map[(d, idx)] = i
    for i, e in enumerate(cn_entries):
        d = e.get('disc')
        if d and d in common_discs:
            idx = cn_disc_idx.get(d, 0)
            cn_disc_idx[d] = idx + 1
            cn_disc_map[(d, idx)] = i
    for key, en_pos in en_disc_map.items():
        if key in cn_disc_map:
            disc_anchors.append((en_pos, cn_disc_map[key]))

    # 合并所有锚点
    all_anchors = set()
    for a in disc_anchors:
        all_anchors.add(a)
    for a in extra_anchors:
        all_anchors.add(a)

    anchors = sorted(all_anchors, key=lambda x: x[0])

    # 过滤无效锚点（保持单调性）
    valid_anchors = []
    max_cn = -1
    for ep, cp in anchors:
        if cp > max_cn:
            valid_anchors.append((ep, cp))
            max_cn = cp

    # 分段对齐
    matches = {}
    prev_en, prev_cn = -1, -1
    for en_pos, cn_pos in valid_anchors:
        # 对齐两个锚点之间的条目
        en_between = list(range(prev_en + 1, en_pos))
        cn_between = list(range(prev_cn + 1, cn_pos))
        for ep, cp in zip(en_between, cn_between):
            matches[ep] = cp
        matches[en_pos] = cn_pos
        prev_en, prev_cn = en_pos, cn_pos

    # 对齐最后一个锚点之后的
    en_after = list(range(prev_en + 1, len(en_entries)))
    cn_after = list(range(prev_cn + 1, len(cn_entries)))
    for ep, cp in zip(en_after, cn_after):
        matches[ep] = cp

    return matches, valid_anchors


def generate_items(static_translations):
    print("\n=== 生成 items_translations.json ===")
    en = load_json(os.path.join(EN_DIR, 'items.json'))
    cn = load_json(os.path.join(CN_DIR, 'items.json'))

    en_groups = {g['id']: g for g in en['result']}
    cn_groups = {g['id']: g for g in cn['result']}

    # 从 static.json 提取通货对照作为额外锚点
    currency_anchors = []
    if 'Currency' in {g['id'] for g in load_json(os.path.join(EN_DIR, 'static.json'))['result']}:
        en_static = load_json(os.path.join(EN_DIR, 'static.json'))
        cn_static = load_json(os.path.join(CN_DIR, 'static.json'))
        en_curr = {e['id']: e['text'] for e in en_static['result'][0]['entries']}
        cn_curr = {e['id']: e['text'] for e in cn_static['result'][0]['entries']}
        known = {en_curr[eid]: cn_curr[eid] for eid in en_curr if eid in cn_curr}

        if 'currency' in en_groups and 'currency' in cn_groups:
            en_currency = en_groups['currency']['entries']
            cn_currency = cn_groups['currency']['entries']
            for en_text, cn_text in known.items():
                ep = next((i for i, e in enumerate(en_currency) if e.get('type') == en_text), -1)
                cp = next((i for i, e in enumerate(cn_currency) if e.get('type') == cn_text), -1)
                if ep >= 0 and cp >= 0:
                    currency_anchors.append((ep, cp))

    result = {}
    total_matched = 0
    total_unmatched = 0

    for gid, en_group in en_groups.items():
        if gid not in cn_groups:
            continue
        cn_group = cn_groups[gid]

        # 分组 label
        en_label = en_group.get('label', '')
        cn_label = cn_group.get('label', '')
        if en_label and cn_label:
            result[f"label:{en_label}"] = {'field': 'label', 'group': gid, 'en': en_label, 'cn': cn_label}

        en_entries = en_group['entries']
        cn_entries = cn_group['entries']

        # 额外锚点（仅currency分组）
        extra = currency_anchors if gid == 'currency' else []

        # 对齐
        matches, anchors = align_entries(en_entries, cn_entries, extra)

        # 生成对照
        for en_pos, cn_pos in matches.items():
            en_entry = en_entries[en_pos]
            cn_entry = cn_entries[cn_pos]

            # type
            en_type = en_entry.get('type', '')
            cn_type = cn_entry.get('type', '')
            if en_type and cn_type:
                key = f"type:{en_type}"
                if key not in result:
                    result[key] = {'field': 'type', 'group': gid, 'en': en_type, 'cn': cn_type}
                    total_matched += 1

            # text
            en_text = en_entry.get('text', '')
            cn_text = cn_entry.get('text', '')
            if en_text and cn_text:
                key = f"text:{en_text}"
                result[key] = {
                    'field': 'text', 'group': gid,
                    'disc': en_entry.get('disc'),
                    'en': en_text, 'cn': cn_text
                }
                total_matched += 1

            # name
            en_name = en_entry.get('name', '')
            cn_name = cn_entry.get('name', '')
            if en_name and cn_name:
                key = f"name:{en_name}"
                result[key] = {
                    'field': 'name', 'group': gid,
                    'disc': en_entry.get('disc'),
                    'en': en_name, 'cn': cn_name
                }
                total_matched += 1

        unmatched = len(en_entries) - len(matches)
        total_unmatched += unmatched
        if unmatched > 0 or len(anchors) > 0:
            print(f"  {gid}: 匹配{len(matches)}/{len(en_entries)}, 锚点{len(anchors)}个, 未匹配{unmatched}")

    print(f"  总计: 匹配 {total_matched} 条, 未匹配 {total_unmatched} 条")
    save_json(result, os.path.join(OUT_DIR, 'items_translations.json'))
    return result


# ============================================================
# 验证
# ============================================================
def verify():
    print("\n=== 验证用户提到的示例 ===")
    items = load_json(os.path.join(OUT_DIR, 'items_translations.json'))

    examples = [
        ('type:Electroshock Scroll', '电击卷轴'),
        ('type:Divine Ire', '圣怨'),
        ('text:Divine Ire of Holy Lightning', '神雷之圣怨'),
        ('type:Viridian Jewel', '翠绿珠宝'),
        ('text:Spirit Guards Viridian Jewel', '精神守护 翠绿珠宝'),
        ('name:Spirit Guards', '精神守护'),
    ]

    all_ok = True
    for key, expected_cn in examples:
        if key in items:
            actual = items[key]['cn']
            status = '✓' if actual == expected_cn else f'✗ (期望:{expected_cn})'
            if actual != expected_cn:
                all_ok = False
            print(f"  {status} {key}")
            print(f"    en: {items[key]['en']}")
            print(f"    cn: {actual}")
        else:
            print(f"  ✗ {key} 未找到")
            all_ok = False

    # alt_x 示例
    print("\n  disc=alt_x 示例:")
    altx = {k: v for k, v in items.items() if v.get('disc') == 'alt_x'}
    print(f"    共 {len(altx)} 条")
    for k, v in list(altx.items())[:3]:
        print(f"    {v['en']} -> {v['cn']}")

    return all_ok


if __name__ == '__main__':
    static = generate_static()
    stats = generate_stats()
    items = generate_items(static)
    ok = verify()
    print(f"\n=== 完成 {'✓ 全部正确' if ok else '✗ 存在错误'} ===")
