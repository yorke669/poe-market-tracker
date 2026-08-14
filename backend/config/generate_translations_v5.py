#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成 POE 中英文对照文件 v5
- static.json: 按 id 匹配
- stats.json: 按 id 匹配
- items.json:
  1. 分离普通物品(只有type)和复杂物品(有name/text/disc)
  2. 普通物品对齐：归一化类别序列对齐(difflib) + 锚点辅助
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
# 归一化类别提取
# ============================================================
# 英文具体类别 -> 归一化大类
EN_CAT_NORMALIZE = {
    # 饰品
    'Amulet': 'Amulet', 'Talisman': 'Talisman',
    'Sash': 'Belt', 'Belt': 'Belt', 'Vise': 'Belt', 'Obi': 'Belt',
    'Ring': 'Ring', 'Hoop': 'Ring', 'Trinket': 'Trinket',
    'Quiver': 'Quiver',
    # 珠宝/药剂/地图/卡片
    'Jewel': 'Jewel', 'Flask': 'Flask', 'Map': 'Map', 'Card': 'Card',
    # 武器
    'Sword': 'Sword', 'Axe': 'Axe', 'Mace': 'Mace', 'Dagger': 'Dagger',
    'Claw': 'Claw', 'Wand': 'Wand', 'Staff': 'Staff', 'Bow': 'Bow',
    'Shield': 'Shield', 'Sceptre': 'Sceptre', 'Rapier': 'Rapier', 'Gun': 'Gun',
    # 护甲
    'Helmet': 'Helmet', 'Armour': 'Armour', 'Gloves': 'Gloves', 'Boots': 'Boots',
    'Robe': 'Armour', 'Corset': 'Armour', 'Plate': 'Armour', 'Leather': 'Armour',
    'Crown': 'Helmet', 'Circlet': 'Helmet', 'Hat': 'Helmet', 'Hood': 'Helmet',
    'Mask': 'Helmet', 'Veil': 'Helmet', 'Visage': 'Helmet', 'Sallet': 'Helmet',
    'Bascinet': 'Helmet', 'Greathelm': 'Helmet', 'Close': 'Helmet',
    'Gauntlets': 'Gloves', 'Mitts': 'Gloves', 'Gloves': 'Gloves', 'Hands': 'Gloves',
    'Sabatons': 'Boots', 'Greaves': 'Boots', 'Boots': 'Boots', 'Feet': 'Boots',
    'Vest': 'Armour', 'Robe': 'Armour', 'Regalia': 'Armour', 'Garb': 'Armour',
    'Wrap': 'Armour', 'Silks': 'Armour', 'Garment': 'Armour', 'Attire': 'Armour',
    'Coat': 'Armour', 'Jacket': 'Armour', 'Doublet': 'Armour', 'Hauberk': 'Armour',
    'Brigandine': 'Armour', 'Cuirass': 'Armour', 'Plate': 'Armour', 'Carapace': 'Armour',
    'Aegis': 'Shield', 'Buckler': 'Shield', 'Shield': 'Shield', 'Spire': 'Shield',
    'Tower': 'Shield', 'Golem': 'Shield',
}

# 中文后缀 -> 归一化大类
CN_SUFFIX_TO_CAT = {}
for suf in ['护身符', '项链', '护符', '坠']: CN_SUFFIX_TO_CAT[suf] = 'Amulet'
for suf in ['魔符']: CN_SUFFIX_TO_CAT[suf] = 'Talisman'
for suf in ['腰带', '饰带', '束带']: CN_SUFFIX_TO_CAT[suf] = 'Belt'
for suf in ['戒指', '之戒', '骨环', '环']: CN_SUFFIX_TO_CAT[suf] = 'Ring'
for suf in ['饰品']: CN_SUFFIX_TO_CAT[suf] = 'Trinket'
for suf in ['箭袋']: CN_SUFFIX_TO_CAT[suf] = 'Quiver'
for suf in ['珠宝', '凝珠宝', '星团珠宝']: CN_SUFFIX_TO_CAT[suf] = 'Jewel'
for suf in ['药剂', '瓶']: CN_SUFFIX_TO_CAT[suf] = 'Flask'
for suf in ['地图']: CN_SUFFIX_TO_CAT[suf] = 'Map'
for suf in ['卡片', '命运卡', '卡']: CN_SUFFIX_TO_CAT[suf] = 'Card'
for suf in ['剑']: CN_SUFFIX_TO_CAT[suf] = 'Sword'
for suf in ['斧']: CN_SUFFIX_TO_CAT[suf] = 'Axe'
for suf in ['锤']: CN_SUFFIX_TO_CAT[suf] = 'Mace'
for suf in ['匕首', '匕']: CN_SUFFIX_TO_CAT[suf] = 'Dagger'
for suf in ['爪']: CN_SUFFIX_TO_CAT[suf] = 'Claw'
for suf in ['法杖', '杖']: CN_SUFFIX_TO_CAT[suf] = 'Wand'
for suf in ['长杖']: CN_SUFFIX_TO_CAT[suf] = 'Staff'
for suf in ['弓']: CN_SUFFIX_TO_CAT[suf] = 'Bow'
for suf in ['盾']: CN_SUFFIX_TO_CAT[suf] = 'Shield'
for suf in ['权杖']: CN_SUFFIX_TO_CAT[suf] = 'Sceptre'
for suf in ['细剑']: CN_SUFFIX_TO_CAT[suf] = 'Rapier'
for suf in ['枪械', '枪']: CN_SUFFIX_TO_CAT[suf] = 'Gun'
for suf in ['头盔', '盔', '皇冠', '头环', '帽子', '兜帽', '面具', '面纱']: CN_SUFFIX_TO_CAT[suf] = 'Helmet'
for suf in ['护甲', '胸甲', '甲', '铠', '袍', '衣', '外衣', '夹克', '背心', '礼服']: CN_SUFFIX_TO_CAT[suf] = 'Armour'
for suf in ['手套', '套', '护手', '手甲']: CN_SUFFIX_TO_CAT[suf] = 'Gloves'
for suf in ['鞋子', '靴', '战靴', '足甲']: CN_SUFFIX_TO_CAT[suf] = 'Boots'
# 通货类（从static.json学习的补充）
for suf in ['石', '卷轴', '精华', '碎片', '裂片', '化石', '宝珠', '油', '烬', '液', '命能',
            '催化剂', '共振器', '孕育石', '圣甲虫', '钉', '片', '球', '粉', '晶', '核',
            '器', '杯', '盘', '板', '符', '章', '像', '角', '手', '冠', '囊', '镜', '灯',
            '炉', '灶', '台', '座', '坛', '棺', '骨', '牙', '羽', '血', '灰', '尘', '雾',
            '烟', '光', '影', '印', '记', '币', '钥', '珠', '宝', '玉', '铁', '钢', '金',
            '银', '铜', '锡', '铅', '锌', '神泪', '发辫', '弹珠', '金币', '钥匙', '封界印',
            '制箱岩', '护甲片', '制图钉', '文身', '猎魔夹', '六分仪', '透镜', '神器', '印记',
            '罗盘', '法器', '魔瓶', '铸币', '废金属', '骨牌', '徽章', '符文', '圣油', '嵌板',
            '报告', '核心', '重组器', '瓮', '烛台', '人骨', '之石', '之瓮', '线圈', '组装体',
            '之镜', '之箱', '胸像', '神像', '烧瓶', '女神', '金鹮', '水晶', '冰', '之印',
            '熏香', '遗产', '灶台', '封印', '之血', '决心', '冒险', '之杖', '之剑', '之冠',
            '塑像', '酒杯', '祭符', '卷册', '之手', '之角', '烟斗', '炼金杯', '福袋']:
    if suf not in CN_SUFFIX_TO_CAT:
        CN_SUFFIX_TO_CAT[suf] = 'Currency'


def get_en_norm_category(name):
    """提取英文物品的归一化类别"""
    if ' of ' in name:
        cat = name.split(' of ')[0]
    else:
        parts = name.split()
        cat = parts[-1] if parts else name
    return EN_CAT_NORMALIZE.get(cat, cat)


def get_cn_norm_category(name):
    """提取中文物品的归一化类别"""
    # 特殊处理 "戒指：XXX" 格式
    if '：' in name:
        prefix = name.split('：')[0]
        if prefix in CN_SUFFIX_TO_CAT:
            return CN_SUFFIX_TO_CAT[prefix]
    for suf in sorted(CN_SUFFIX_TO_CAT.keys(), key=len, reverse=True):
        if name.endswith(suf):
            return CN_SUFFIX_TO_CAT[suf]
    return name  # 找不到就用原名


def learn_category_map(static_translations):
    """从 static.json Currency 分组学习英文类别 -> 中文后缀"""
    cat_map = defaultdict(Counter)
    for key, entry in static_translations.items():
        if entry.get('field') == 'text' and entry.get('group') == 'Currency':
            en_cat = get_en_norm_category(entry['en'])
            cn_cat = get_cn_suffix(entry['cn'])
            cat_map[en_cat][cn_cat] += 1
    result = {}
    for en_cat, cn_counter in cat_map.items():
        result[en_cat] = cn_counter.most_common(1)[0][0]
    return result


# 中文后缀列表（用于从 static.json 学习）
CN_SUFFIX_LIST = [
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
    '透镜', '神器', '印记', '罗盘', '法器', '魔瓶',
    '铸币', '废金属', '骨牌', '徽章', '符文', '圣油', '嵌板',
    '报告', '核心', '瓮', '烛台', '人骨', '之石', '之瓮', '线圈', '组装体',
    '之镜', '之箱', '胸像', '神像', '烧瓶', '女神', '金鹮',
    '水晶', '冰', '之印', '熏香', '遗产', '灶台', '封印',
    '之血', '决心', '冒险', '之杖', '之剑', '之冠', '塑像', '酒杯',
    '面具', '祭符', '卷册', '之手', '之角', '烟斗', '炼金杯', '福袋',
]


def get_cn_suffix(name):
    """提取中文物品的后缀"""
    for suf in sorted(CN_SUFFIX_LIST, key=len, reverse=True):
        if name.endswith(suf):
            return suf
    return name[-2:] if len(name) >= 2 else name


def cn_to_en_category(cn_name, cat_map):
    """把中文物品名转换成英文类别（优先用 cat_map，后备用归一化）"""
    cn_suf = get_cn_suffix(cn_name)
    # 反向查找 cat_map
    for en_cat, mapped_cn in cat_map.items():
        if mapped_cn == cn_suf:
            return en_cat
    # 后备：归一化类别
    return get_cn_norm_category(cn_name)


def align_by_category(en_items, cn_items, cat_map=None):
    """基于类别的序列对齐，返回 [(en_idx, cn_idx), ...]"""
    if not en_items or not cn_items:
        return []
    en_cats = [get_en_norm_category(e['type']) for e in en_items]
    if cat_map:
        cn_cats = [cn_to_en_category(e['type'], cat_map) for e in cn_items]
    else:
        cn_cats = [get_cn_norm_category(e['type']) for e in cn_items]
    sm = difflib.SequenceMatcher(None, en_cats, cn_cats)
    matches = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            for k in range(i2 - i1):
                matches.append((i1 + k, j1 + k))
    return matches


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
    return len(entry) == 1 and 'type' in entry


def generate_items(static_translations):
    print("\n=== 生成 items_translations.json ===")
    en = load_json(os.path.join(EN_DIR, 'items.json'))
    cn = load_json(os.path.join(CN_DIR, 'items.json'))
    en_groups = {g['id']: g for g in en['result']}
    cn_groups = {g['id']: g for g in cn['result']}

    # currency 已知对照（从 static.json）
    currency_known = {}
    for key, entry in static_translations.items():
        if entry.get('group') == 'Currency' and entry.get('field') == 'text':
            currency_known[entry['en']] = entry['cn']

    # 学习类别映射（从 static.json Currency 分组）
    cat_map = learn_category_map(static_translations)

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

        # 分离普通物品和复杂物品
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
            for en_text, cn_text in currency_known.items():
                ep = next((idx for idx, (_, e) in enumerate(en_simple) if e['type'] == en_text), -1)
                cp = next((idx for idx, (_, e) in enumerate(cn_simple) if e['type'] == cn_text), -1)
                if ep >= 0 and cp >= 0:
                    anchors.append((ep, cp))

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

        if valid_anchors:
            # 有锚点：分段对齐
            simple_matches = []
            prev_en, prev_cn = -1, -1
            for en_pos, cn_pos in valid_anchors:
                # 锚点之间用类别对齐
                en_seg = en_simple_entries[prev_en + 1:en_pos]
                cn_seg = cn_simple_entries[prev_cn + 1:cn_pos]
                if en_seg and cn_seg:
                    seg_matches = align_by_category(en_seg, cn_seg, cat_map)
                    # 退化：如果匹配率太低，按顺序对齐
                    min_len = min(len(en_seg), len(cn_seg))
                    if min_len > 0 and len(seg_matches) < min_len * 0.3:
                        seg_matches = [(i, i) for i in range(min_len)]
                    for ei, ci in seg_matches:
                        simple_matches.append((prev_en + 1 + ei, prev_cn + 1 + ci))
                simple_matches.append((en_pos, cn_pos))
                prev_en, prev_cn = en_pos, cn_pos
            # 最后一段
            en_seg = en_simple_entries[prev_en + 1:]
            cn_seg = cn_simple_entries[prev_cn + 1:]
            if en_seg and cn_seg:
                seg_matches = align_by_category(en_seg, cn_seg, cat_map)
                min_len = min(len(en_seg), len(cn_seg))
                if min_len > 0 and len(seg_matches) < min_len * 0.3:
                    seg_matches = [(i, i) for i in range(min_len)]
                for ei, ci in seg_matches:
                    simple_matches.append((prev_en + 1 + ei, prev_cn + 1 + ci))
        else:
            # 无锚点：直接用类别对齐
            simple_matches = align_by_category(en_simple_entries, cn_simple_entries, cat_map)
            # 退化：如果匹配率太低，按顺序对齐
            min_len = min(len(en_simple_entries), len(cn_simple_entries))
            if min_len > 0 and len(simple_matches) < min_len * 0.3:
                simple_matches = [(i, i) for i in range(min_len)]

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

                    if 'type' in en_entry and 'type' in cn_entry:
                        key = f"type:{en_entry['type']}"
                        if key not in result:
                            result[key] = {'field': 'type', 'group': gid, 'en': en_entry['type'], 'cn': cn_entry['type']}
                            total += 1

                    if 'text' in en_entry and 'text' in cn_entry:
                        key = f"text:{en_entry['text']}"
                        result[key] = {
                            'field': 'text', 'group': gid,
                            'disc': disc, 'en': en_entry['text'], 'cn': cn_entry['text']
                        }
                        total += 1

                    if 'name' in en_entry and 'name' in cn_entry:
                        key = f"name:{en_entry['name']}"
                        result[key] = {
                            'field': 'name', 'group': gid,
                            'disc': disc, 'en': en_entry['name'], 'cn': cn_entry['name']
                        }
                        total += 1

        print(f"  {gid}: 普通{len(en_simple)}/{len(cn_simple)}, 复杂{len(en_complex)}/{len(cn_complex)}, "
              f"锚点{len(valid_anchors)}, 匹配{len(simple_matches)}, type_map{len(type_map)}")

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
        ('name:Headhunter', '猎首'),  # 额外验证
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
