#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成 POE 中英文对照文件 v4
- static.json: 按 id 匹配
- stats.json: 按 id 匹配
- items.json:
  1. 分离普通物品(只有type)和复杂物品(有name/text/disc)
  2. 普通物品对齐：数量一致直接按顺序；不一致用锚点+类别序列对齐
  3. 从普通物品对齐建立 type_map
  4. 复杂物品按 (type, disc) 分组，用 type_map + 序号匹配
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
# 类别提取
# ============================================================
def get_en_category(name):
    if ' of ' in name:
        return name.split(' of ')[0]
    parts = name.split()
    return parts[-1] if parts else name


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
    '珠宝', '凝珠宝', '星团珠宝', '护身符', '戒指', '腰带',
    '箭袋', '药剂', '地图', '卡片', '文身', '猎魔夹', '六分仪',
    '透镜', '裂片', '神器', '印记', '罗盘', '法器', '魔瓶',
    '铸币', '废金属', '骨牌', '徽章', '金币', '命能', '符文',
    '圣油', '嵌板', '报告', '核心', '重组器', '共振器', '神器',
    '印记', '瓮', '烛台', '人骨', '之石', '之瓮', '线圈', '组装体',
    '之镜', '之箱', '胸像', '神像', '烧瓶', '灯', '女神', '金鹮',
    '水晶', '冰', '之印', '神像', '熏香', '遗产', '灶台', '封印',
    '之血', '决心', '冒险', '之杖', '之剑', '之冠', '塑像', '酒杯',
    '面具', '祭符', '卷册', '之手', '之角', '烟斗', '炼金杯', '裂片',
    '福袋',
]


def get_cn_category(name):
    for suf in sorted(CN_SUFFIXES, key=len, reverse=True):
        if name.endswith(suf):
            return suf
    return name[-2:] if len(name) >= 2 else name


def learn_category_map(static_translations):
    cat_map = defaultdict(Counter)
    for key, entry in static_translations.items():
        if entry.get('field') == 'text' and entry.get('group') == 'Currency':
            en_cat = get_en_category(entry['en'])
            cn_cat = get_cn_category(entry['cn'])
            cat_map[en_cat][cn_cat] += 1
    result = {}
    for en_cat, cn_counter in cat_map.items():
        result[en_cat] = cn_counter.most_common(1)[0][0]
    return result


def cn_to_en_category(cn_name, cat_map):
    cn_cat = get_cn_category(cn_name)
    for en_cat, mapped_cn in cat_map.items():
        if mapped_cn == cn_cat:
            return en_cat
    return cn_cat


# ============================================================
# 1. static.json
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
# 2. stats.json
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
# 3. items.json
# ============================================================
def is_simple(entry):
    """普通物品：只有type字段"""
    return len(entry) == 1 and 'type' in entry


def align_simple_items(en_simple, cn_simple, cat_map, anchors=None):
    """
    对齐普通物品
    返回: [(en_idx, cn_idx), ...]
    """
    if anchors is None:
        anchors = []

    # 如果没有锚点且数量一致，直接按顺序
    if not anchors and len(en_simple) == len(cn_simple):
        return [(i, i) for i in range(len(en_simple))]

    # 如果没有锚点但数量不一致，先用类别对齐
    if not anchors:
        en_cats = [get_en_category(e['type']) for e in en_simple]
        cn_cats = [cn_to_en_category(e['type'], cat_map) for e in cn_simple]
        sm = difflib.SequenceMatcher(None, en_cats, cn_cats)
        matches = []
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == 'equal':
                for k in range(i2 - i1):
                    matches.append((i1 + k, j1 + k))
        # 如果类别对齐匹配率太低，退化为按顺序对齐（取较短长度）
        min_len = min(len(en_simple), len(cn_simple))
        if min_len > 0 and len(matches) < min_len * 0.3:
            return [(i, i) for i in range(min_len)]
        return matches

    # 有锚点：分段对齐
    # anchors 是 (en_pos_in_full, cn_pos_in_full)，需要转换成在 simple 列表中的索引
    # 这里简化：直接用全局位置分段
    # 实际上调用方会传入已转换好的锚点
    matches = []
    prev_en, prev_cn = -1, -1
    for en_pos, cn_pos in anchors:
        # 之间的物品
        en_seg_idx = list(range(prev_en + 1, en_pos))
        cn_seg_idx = list(range(prev_cn + 1, cn_pos))
        en_seg = [en_simple[i] for i in en_seg_idx]
        cn_seg = [cn_simple[i] for i in cn_seg_idx]

        seg_matches = _align_segment(en_seg, cn_seg, en_seg_idx, cn_seg_idx, cat_map)
        matches.extend(seg_matches)
        matches.append((en_pos, cn_pos))
        prev_en, prev_cn = en_pos, cn_pos

    # 最后一段
    en_seg_idx = list(range(prev_en + 1, len(en_simple)))
    cn_seg_idx = list(range(prev_cn + 1, len(cn_simple)))
    en_seg = [en_simple[i] for i in en_seg_idx]
    cn_seg = [cn_simple[i] for i in cn_seg_idx]
    seg_matches = _align_segment(en_seg, cn_seg, en_seg_idx, cn_seg_idx, cat_map)
    matches.extend(seg_matches)

    return matches


def _align_segment(en_seg, cn_seg, en_seg_idx, cn_seg_idx, cat_map):
    """对齐一个分段：数量一致直接对齐，不一致用类别对齐，匹配率低则退化"""
    if not en_seg or not cn_seg:
        return []
    if len(en_seg) == len(cn_seg):
        return [(en_seg_idx[i], cn_seg_idx[i]) for i in range(len(en_seg))]

    # 数量不一致：类别对齐
    en_cats = [get_en_category(e['type']) for e in en_seg]
    cn_cats = [cn_to_en_category(e['type'], cat_map) for e in cn_seg]
    sm = difflib.SequenceMatcher(None, en_cats, cn_cats)
    seg_matches = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            for k in range(i2 - i1):
                seg_matches.append((en_seg_idx[i1 + k], cn_seg_idx[j1 + k]))

    # 退化：如果匹配率太低，按顺序对齐取较短长度
    min_len = min(len(en_seg), len(cn_seg))
    if min_len > 0 and len(seg_matches) < min_len * 0.3:
        return [(en_seg_idx[i], cn_seg_idx[i]) for i in range(min_len)]
    return seg_matches


def generate_items(static_translations):
    print("\n=== 生成 items_translations.json ===")
    en = load_json(os.path.join(EN_DIR, 'items.json'))
    cn = load_json(os.path.join(CN_DIR, 'items.json'))
    en_groups = {g['id']: g for g in en['result']}
    cn_groups = {g['id']: g for g in cn['result']}

    cat_map = learn_category_map(static_translations)
    print(f"  学习到 {len(cat_map)} 个类别映射")

    # currency 已知对照
    currency_known = {}
    for key, entry in static_translations.items():
        if entry.get('group') == 'Currency' and entry.get('field') == 'text':
            currency_known[entry['en']] = entry['cn']

    result = {}
    total = 0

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

        # 分离普通物品和复杂物品，记录原始位置
        en_simple = []  # (orig_idx, entry)
        en_complex = []
        for i, e in enumerate(en_entries):
            if is_simple(e):
                en_simple.append((i, e))
            else:
                en_complex.append((i, e))

        cn_simple = []
        cn_complex = []
        for i, e in enumerate(cn_entries):
            if is_simple(e):
                cn_simple.append((i, e))
            else:
                cn_complex.append((i, e))

        # 收集锚点（在 simple 列表中的索引）
        anchors = []
        if gid == 'currency':
            # static.json 已知对照
            for en_text, cn_text in currency_known.items():
                ep = next((idx for idx, (_, e) in enumerate(en_simple) if e['type'] == en_text), -1)
                cp = next((idx for idx, (_, e) in enumerate(cn_simple) if e['type'] == cn_text), -1)
                if ep >= 0 and cp >= 0:
                    anchors.append((ep, cp))

        # disc 物品作为锚点（在 complex 中，但它们的 type 也在 simple 中？不，disc物品是complex）
        # disc 物品不适合作为 simple 对齐的锚点，因为它们不在 simple 列表中
        # 但可以用它们的 type 来辅助... 暂时不用

        # 过滤锚点单调性
        anchors.sort()
        valid_anchors = []
        max_cn = -1
        for ep, cp in anchors:
            if cp > max_cn:
                valid_anchors.append((ep, cp))
                max_cn = cp

        # 对齐普通物品
        en_simple_entries = [e for _, e in en_simple]
        cn_simple_entries = [e for _, e in cn_simple]
        simple_matches = align_simple_items(en_simple_entries, cn_simple_entries, cat_map, valid_anchors)

        # 建立 type_map
        type_map = {}
        for en_idx, cn_idx in simple_matches:
            en_type = en_simple[en_idx][1]['type']
            cn_type = cn_simple[cn_idx][1]['type']
            type_map[en_type] = cn_type

        # 普通物品加入结果
        for en_idx, cn_idx in simple_matches:
            en_type = en_simple[en_idx][1]['type']
            cn_type = cn_simple[cn_idx][1]['type']
            key = f"type:{en_type}"
            if key not in result:
                result[key] = {'field': 'type', 'group': gid, 'en': en_type, 'cn': cn_type}
                total += 1

        # 复杂物品按 (type, disc) 分组
        en_by_key = defaultdict(list)
        cn_by_key = defaultdict(list)
        for orig_idx, e in en_complex:
            k = (e.get('type', ''), e.get('disc', None))
            en_by_key[k].append((orig_idx, e))
        for orig_idx, e in cn_complex:
            k = (e.get('type', ''), e.get('disc', None))
            cn_by_key[k].append((orig_idx, e))

        # 匹配复杂物品
        for (en_type, disc), en_list in en_by_key.items():
            cn_type = type_map.get(en_type, en_type)
            cn_key = (cn_type, disc)
            cn_list = cn_by_key.get(cn_key, [])

            for idx, (en_orig, en_entry) in enumerate(en_list):
                if idx < len(cn_list):
                    cn_orig, cn_entry = cn_list[idx]

                    # type
                    if 'type' in en_entry and 'type' in cn_entry:
                        key = f"type:{en_entry['type']}"
                        if key not in result:
                            result[key] = {'field': 'type', 'group': gid, 'en': en_entry['type'], 'cn': cn_entry['type']}
                            total += 1

                    # text
                    if 'text' in en_entry and 'text' in cn_entry:
                        key = f"text:{en_entry['text']}"
                        result[key] = {
                            'field': 'text', 'group': gid,
                            'disc': disc, 'en': en_entry['text'], 'cn': cn_entry['text']
                        }
                        total += 1

                    # name
                    if 'name' in en_entry and 'name' in cn_entry:
                        key = f"name:{en_entry['name']}"
                        result[key] = {
                            'field': 'name', 'group': gid,
                            'disc': disc, 'en': en_entry['name'], 'cn': cn_entry['name']
                        }
                        total += 1

        print(f"  {gid}: 普通{len(en_simple)}/{len(cn_simple)}, 复杂{len(en_complex)}/{len(cn_complex)}, "
              f"锚点{len(valid_anchors)}, type_map{len(type_map)}")

    print(f"  总计: {total} 条")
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
