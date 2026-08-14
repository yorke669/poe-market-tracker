#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成 POE 中英文对照文件 v3
- static.json: 按 id 匹配
- stats.json: 按 id 匹配
- items.json:
  1. 从 static.json 学习类别映射（Orb->石, Scroll->卷轴等）
  2. 锚点：static.json已知通货对照 + disc物品（数量一致时）
  3. 锚点之间用基于类别的序列对齐（difflib）匹配普通物品
  4. 独特物品按 (type, disc) 分组后按序号匹配
"""

import json
import os
import difflib
from collections import Counter, defaultdict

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


# ============================================================
# 类别提取和映射
# ============================================================
def get_en_category(name):
    """提取英文物品类别：Orb of Alteration -> Orb, Electroshock Scroll -> Scroll"""
    if ' of ' in name:
        return name.split(' of ')[0]
    parts = name.split()
    return parts[-1] if parts else name


# 中文常见物品类别后缀（从长到短）
CN_SUFFIXES = [
    '孕育石', '共振器', '催化剂', '圣甲虫', '命运卡', '侦察报告',
    '力量核心', '重组器', '符文嵌板', '命能', '卷轴', '精华',
    '碎片', '裂片', '化石', '宝珠', '神泪', '发辫', '弹珠',
    '金币', '钥匙', '封界印', '制箱岩', '护甲片', '制图钉',
    '崇高石', '混沌石', '改造石', '点金石', '神圣石', '富豪石',
    '机会石', '蜕变石', '后悔石', '祝福石', '剥离石', '远古石',
    '平行石', '幻色石', '链结石', '工匠石', '磨刀石', '石',
    '油', '钉', '球', '片', '粉', '液', '烬', '晶', '核',
    '器', '瓶', '杯', '盘', '板', '环', '符', '章', '像',
    '角', '手', '冠', '杖', '剑', '盾', '甲', '盔', '靴',
    '套', '弓', '爪', '匕', '枪', '锤', '斧', '戒', '带',
    '袋', '囊', '镜', '灯', '炉', '灶', '台', '座', '坛',
    '棺', '骨', '牙', '羽', '血', '灰', '尘', '雾', '烟',
    '光', '影', '印', '记', '卡', '币', '钥', '珠', '宝',
    '玉', '铁', '钢', '金', '银', '铜', '锡', '铅', '锌',
]


def get_cn_category(name):
    """提取中文物品类别"""
    for suf in sorted(CN_SUFFIXES, key=len, reverse=True):
        if name.endswith(suf):
            return suf
    return name[-2:] if len(name) >= 2 else name


def learn_category_map(static_translations):
    """从已知对照学习英文类别 -> 中文类别映射"""
    cat_map = defaultdict(Counter)
    for key, entry in static_translations.items():
        if entry.get('field') == 'text' and entry.get('group') == 'Currency':
            en_cat = get_en_category(entry['en'])
            cn_cat = get_cn_category(entry['cn'])
            cat_map[en_cat][cn_cat] += 1
    # 取每个英文类别最常见的中文类别
    result = {}
    for en_cat, cn_counter in cat_map.items():
        result[en_cat] = cn_counter.most_common(1)[0][0]
    return result


def cn_to_en_category(cn_name, cat_map):
    """把中文物品名转换成英文类别（用于序列对齐）"""
    cn_cat = get_cn_category(cn_name)
    # 反向查找
    for en_cat, mapped_cn in cat_map.items():
        if mapped_cn == cn_cat:
            return en_cat
    return cn_cat  # 找不到就用中文类别本身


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
# 3. items.json: 多锚点 + 类别对齐 + (type,disc)分组匹配
# ============================================================
def align_with_categories(en_list, cn_list, cat_map):
    """
    基于类别的序列对齐
    en_list, cn_list: 物品条目列表（只有type的普通物品）
    返回: [(en_idx, cn_idx), ...] 匹配对
    """
    if not en_list or not cn_list:
        return []

    en_cats = [get_en_category(e['type']) for e in en_list]
    cn_cats = [cn_to_en_category(e['type'], cat_map) for e in cn_list]

    sm = difflib.SequenceMatcher(None, en_cats, cn_cats)
    matches = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            for k in range(i2 - i1):
                matches.append((i1 + k, j1 + k))
    return matches


def generate_items(static_translations):
    print("\n=== 生成 items_translations.json ===")
    en = load_json(os.path.join(EN_DIR, 'items.json'))
    cn = load_json(os.path.join(CN_DIR, 'items.json'))

    en_groups = {g['id']: g for g in en['result']}
    cn_groups = {g['id']: g for g in cn['result']}

    # 学习类别映射
    cat_map = learn_category_map(static_translations)
    print(f"  学习到 {len(cat_map)} 个类别映射")

    # 从 static.json 获取通货对照作为额外锚点
    currency_known = {}
    for key, entry in static_translations.items():
        if entry.get('group') == 'Currency' and entry.get('field') == 'text':
            currency_known[entry['en']] = entry['cn']

    result = {}
    total_matched = 0
    total_skipped = 0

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

        # === 第一步：收集锚点 ===
        anchors = set()  # (en_pos, cn_pos)

        # 锚点1: currency分组用static.json已知对照
        if gid == 'currency':
            for en_text, cn_text in currency_known.items():
                ep = next((i for i, e in enumerate(en_entries) if e.get('type') == en_text), -1)
                cp = next((i for i, e in enumerate(cn_entries) if e.get('type') == cn_text), -1)
                if ep >= 0 and cp >= 0:
                    anchors.add((ep, cp))

        # 锚点2: 有 disc 且数量一致的物品
        en_disc_count = Counter(e.get('disc') for e in en_entries if e.get('disc'))
        cn_disc_count = Counter(e.get('disc') for e in cn_entries if e.get('disc'))
        common_discs = {d for d in en_disc_count if en_disc_count[d] == cn_disc_count.get(d, 0)}

        en_disc_map = {}
        cn_disc_map = {}
        en_disc_idx = defaultdict(int)
        cn_disc_idx = defaultdict(int)
        for i, e in enumerate(en_entries):
            d = e.get('disc')
            if d and d in common_discs:
                idx = en_disc_idx[d]
                en_disc_idx[d] += 1
                en_disc_map[(d, idx)] = i
        for i, e in enumerate(cn_entries):
            d = e.get('disc')
            if d and d in common_discs:
                idx = cn_disc_idx[d]
                cn_disc_idx[d] += 1
                cn_disc_map[(d, idx)] = i
        for key, en_pos in en_disc_map.items():
            if key in cn_disc_map:
                anchors.add((en_pos, cn_disc_map[key]))

        # 过滤锚点，保持单调性
        sorted_anchors = sorted(anchors, key=lambda x: x[0])
        valid_anchors = []
        max_cn = -1
        for ep, cp in sorted_anchors:
            if cp > max_cn:
                valid_anchors.append((ep, cp))
                max_cn = cp

        # === 第二步：在锚点之间用类别对齐匹配普通物品 ===
        type_map = {}  # en_type -> cn_type
        all_matches = {}  # en_pos -> cn_pos

        prev_en, prev_cn = -1, -1
        for en_pos, cn_pos in valid_anchors:
            # 锚点之间的普通物品
            en_seg = [(i, en_entries[i]) for i in range(prev_en + 1, en_pos)
                      if len(en_entries[i]) == 1 and 'type' in en_entries[i]]
            cn_seg = [(i, cn_entries[i]) for i in range(prev_cn + 1, cn_pos)
                      if len(cn_entries[i]) == 1 and 'type' in cn_entries[i]]

            if en_seg and cn_seg:
                # 用类别对齐
                en_items_list = [e for _, e in en_seg]
                cn_items_list = [e for _, e in cn_seg]
                seg_matches = align_with_categories(en_items_list, cn_items_list, cat_map)
                for ei, ci in seg_matches:
                    ep = en_seg[ei][0]
                    cp = cn_seg[ci][0]
                    all_matches[ep] = cp
                    type_map[en_entries[ep]['type']] = cn_entries[cp]['type']

            # 锚点本身
            all_matches[en_pos] = cn_pos
            if 'type' in en_entries[en_pos] and 'type' in cn_entries[cn_pos]:
                type_map[en_entries[en_pos]['type']] = cn_entries[cn_pos]['type']

            prev_en, prev_cn = en_pos, cn_pos

        # 最后一个锚点之后
        en_seg = [(i, en_entries[i]) for i in range(prev_en + 1, len(en_entries))
                  if len(en_entries[i]) == 1 and 'type' in en_entries[i]]
        cn_seg = [(i, cn_entries[i]) for i in range(prev_cn + 1, len(cn_entries))
                  if len(cn_entries[i]) == 1 and 'type' in cn_entries[i]]
        if en_seg and cn_seg:
            en_items_list = [e for _, e in en_seg]
            cn_items_list = [e for _, e in cn_seg]
            seg_matches = align_with_categories(en_items_list, cn_items_list, cat_map)
            for ei, ci in seg_matches:
                ep = en_seg[ei][0]
                cp = cn_seg[ci][0]
                all_matches[ep] = cp
                type_map[en_entries[ep]['type']] = cn_entries[cp]['type']

        # === 第三步：匹配独特物品（有name或text的非普通物品）===
        # 按 (type, disc) 分组
        en_complex = defaultdict(list)
        cn_complex = defaultdict(list)
        for i, e in enumerate(en_entries):
            if not (len(e) == 1 and 'type' in e):
                t = e.get('type', '')
                d = e.get('disc', None)
                en_complex[(t, d)].append((i, e))
        for i, e in enumerate(cn_entries):
            if not (len(e) == 1 and 'type' in e):
                t = e.get('type', '')
                d = e.get('disc', None)
                cn_complex[(t, d)].append((i, e))

        # 用 type_map 匹配
        for (en_type, disc), en_list in en_complex.items():
            cn_type = type_map.get(en_type, en_type)
            cn_key = (cn_type, disc)
            cn_list = cn_complex.get(cn_key, [])

            for idx, (en_pos, en_entry) in enumerate(en_list):
                if idx < len(cn_list):
                    cn_pos, cn_entry = cn_list[idx]
                    all_matches[en_pos] = cn_pos
                    if 'type' in en_entry and 'type' in cn_entry:
                        type_map[en_entry['type']] = cn_entry['type']

        # === 第四步：生成对照条目 ===
        group_matched = 0
        for en_pos, cn_pos in all_matches.items():
            en_entry = en_entries[en_pos]
            cn_entry = cn_entries[cn_pos]

            en_type = en_entry.get('type', '')
            cn_type = cn_entry.get('type', '')
            if en_type and cn_type:
                key = f"type:{en_type}"
                if key not in result:
                    result[key] = {'field': 'type', 'group': gid, 'en': en_type, 'cn': cn_type}
                    group_matched += 1

            en_text = en_entry.get('text', '')
            cn_text = cn_entry.get('text', '')
            if en_text and cn_text:
                key = f"text:{en_text}"
                result[key] = {
                    'field': 'text', 'group': gid,
                    'disc': en_entry.get('disc'),
                    'en': en_text, 'cn': cn_text
                }
                group_matched += 1

            en_name = en_entry.get('name', '')
            cn_name = cn_entry.get('name', '')
            if en_name and cn_name:
                key = f"name:{en_name}"
                result[key] = {
                    'field': 'name', 'group': gid,
                    'disc': en_entry.get('disc'),
                    'en': en_name, 'cn': cn_name
                }
                group_matched += 1

        skipped = len(en_entries) - len(all_matches)
        total_matched += group_matched
        total_skipped += skipped
        if skipped > 0 or len(valid_anchors) > 0:
            print(f"  {gid}: 匹配{len(all_matches)}/{len(en_entries)}, 锚点{len(valid_anchors)}个, 跳过{skipped}")

    print(f"  总计: 生成 {total_matched} 条对照, 跳过 {total_skipped} 条")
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

    # alt_x 统计
    altx = {k: v for k, v in items.items() if v.get('disc') == 'alt_x'}
    print(f"\n  disc=alt_x: {len(altx)} 条")
    for k, v in list(altx.items())[:2]:
        print(f"    {v['en']} -> {v['cn']}")

    return all_ok


if __name__ == '__main__':
    static = generate_static()
    stats = generate_stats()
    items = generate_items(static)
    ok = verify()
    print(f"\n=== 完成 {'✓ 全部正确' if ok else '✗ 存在错误'} ===")
