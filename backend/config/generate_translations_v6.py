#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成 POE 中英文对照文件 v6
基于校准数据的高精度对齐算法

改进点：
1. 利用 item_base_type.json 作为普通物品的高质量锚点
2. 利用 item_name.json 作为复杂物品name字段的校准数据
3. 利用 item.json 作为完整物品的验证数据
4. 改进对齐策略：优先精确匹配，后备序列对齐
5. 增加准确率统计和验证
"""

import json
import os
import difflib
from collections import Counter, defaultdict

CONFIG_DIR = os.path.dirname(os.path.abspath(__file__))
EN_DIR = os.path.join(CONFIG_DIR, 'poe_en_api')
CN_DIR = os.path.join(CONFIG_DIR, 'poe_cn_api')
OUT_DIR = os.path.join(CONFIG_DIR, 'translations')
ZH_EN_DIR = os.path.join(CONFIG_DIR, 'zh-en')

os.makedirs(OUT_DIR, exist_ok=True)


def load_json(path):
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


def save_json(data, path):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"  已保存: {path} ({len(data)} 条)")


# ============================================================
# 加载校准数据
# ============================================================
def load_calibrated_data():
    """加载已校准的对照数据"""
    base_type_path = os.path.join(ZH_EN_DIR, 'item_base_type.json')
    name_path = os.path.join(ZH_EN_DIR, 'item_name.json')
    item_path = os.path.join(ZH_EN_DIR, 'item.json')
    
    calibrated = {
        'base_type': {},  # en_type -> cn_type
        'name': {},       # en_name -> cn_name
        'item': {},       # (en_name, en_type) -> (cn_name, cn_type)
        'item_full': {},  # en_full -> cn_full
    }
    
    # 加载基础类型对照
    if os.path.exists(base_type_path):
        data = load_json(base_type_path)
        calibrated['base_type'] = data
        print(f"  加载校准数据: item_base_type.json ({len(data)} 条)")
    
    # 加载名称对照
    if os.path.exists(name_path):
        data = load_json(name_path)
        calibrated['name'] = data
        print(f"  加载校准数据: item_name.json ({len(data)} 条)")
    
    # 加载完整物品对照
    if os.path.exists(item_path):
        data = load_json(item_path)
        calibrated['item_full'] = data
        # 解析为结构化数据
        for en_full, cn_full in data.items():
            en_parts = en_full.split()
            cn_parts = cn_full.split()
            if len(en_parts) >= 1 and len(cn_parts) >= 1:
                # 假设最后一个部分是类型
                en_name = ' '.join(en_parts[:-1]) if len(en_parts) > 1 else en_parts[0]
                en_type = en_parts[-1] if len(en_parts) > 1 else ''
                cn_name = ' '.join(cn_parts[:-1]) if len(cn_parts) > 1 else cn_parts[0]
                cn_type = cn_parts[-1] if len(cn_parts) > 1 else ''
                calibrated['item'][(en_name, en_type)] = (cn_name, cn_type)
        print(f"  加载校准数据: item.json ({len(data)} 条)")
    
    return calibrated


# ============================================================
# 归一化类别提取（保留V5的逻辑）
# ============================================================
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
    'Vest': 'Armour', 'Regalia': 'Armour', 'Garb': 'Armour',
    'Wrap': 'Armour', 'Silks': 'Armour', 'Garment': 'Armour', 'Attire': 'Armour',
    'Coat': 'Armour', 'Jacket': 'Armour', 'Doublet': 'Armour', 'Hauberk': 'Armour',
    'Brigandine': 'Armour', 'Cuirass': 'Armour', 'Carapace': 'Armour',
    'Aegis': 'Shield', 'Buckler': 'Shield', 'Spire': 'Shield',
    'Tower': 'Shield', 'Golem': 'Shield',
}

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
# 通货类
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
    if '：' in name:
        prefix = name.split('：')[0]
        if prefix in CN_SUFFIX_TO_CAT:
            return CN_SUFFIX_TO_CAT[prefix]
    for suf in sorted(CN_SUFFIX_TO_CAT.keys(), key=len, reverse=True):
        if name.endswith(suf):
            return CN_SUFFIX_TO_CAT[suf]
    return name


# ============================================================
# 改进的对齐算法
# ============================================================
def align_simple_items_v6(en_simple, cn_simple, calibrated):
    """
    V6版本：利用校准数据优先精确匹配
    
    返回：(matches, type_map, stats)
    """
    # 1. 建立校准数据的反向索引
    calibrated_cn_types = {v: k for k, v in calibrated['base_type'].items()}
    
    # 2. 第一轮：精确匹配（使用校准数据）
    exact_matches = []
    en_matched = set()
    cn_matched = set()
    
    for en_idx, (_, en_entry) in enumerate(en_simple):
        en_type = en_entry['type']
        if en_type in calibrated['base_type']:
            cn_type = calibrated['base_type'][en_type]
            # 在中文列表中查找
            for cn_idx, (_, cn_entry) in enumerate(cn_simple):
                if cn_idx not in cn_matched and cn_entry['type'] == cn_type:
                    exact_matches.append((en_idx, cn_idx))
                    en_matched.add(en_idx)
                    cn_matched.add(cn_idx)
                    break
    
    print(f"    精确匹配: {len(exact_matches)} 条")
    
    # 3. 第二轮：对未匹配的物品使用序列对齐
    en_unmatched = [(orig_idx, entry) for orig_idx, entry in en_simple if orig_idx not in en_matched]
    cn_unmatched = [(orig_idx, entry) for orig_idx, entry in cn_simple if orig_idx not in cn_matched]
    
    if en_unmatched and cn_unmatched:
        # 使用类别序列对齐
        en_cats = [get_en_norm_category(entry['type']) for orig_idx, entry in en_unmatched]
        cn_cats = [get_cn_norm_category(entry['type']) for orig_idx, entry in cn_unmatched]
        sm = difflib.SequenceMatcher(None, en_cats, cn_cats)
        
        seq_matches = []
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == 'equal':
                for k in range(i2 - i1):
                    # 映射回原始索引
                    orig_en_idx = en_unmatched[i1 + k][0]
                    orig_cn_idx = cn_unmatched[j1 + k][0]
                    seq_matches.append((orig_en_idx, orig_cn_idx))
        
        print(f"    序列对齐: {len(seq_matches)} 条")
    else:
        seq_matches = []
    
    # 4. 合并匹配结果
    all_matches = exact_matches + seq_matches
    all_matches.sort()
    
    # 5. 建立type_map
    type_map = {}
    for en_idx, cn_idx in all_matches:
        en_type = en_simple[en_idx][1]['type']
        cn_type = cn_simple[cn_idx][1]['type']
        type_map[en_type] = cn_type
    
    stats = {
        'exact': len(exact_matches),
        'sequence': len(seq_matches),
        'total': len(all_matches),
        'coverage': len(all_matches) / len(en_simple) if en_simple else 0
    }
    
    return all_matches, type_map, stats


def align_complex_items_v6(en_complex, cn_complex, type_map, calibrated):
    """
    V6版本：利用校准数据匹配复杂物品
    
    返回：(matches, stats)
    """
    # 1. 第一轮：使用校准数据进行精确匹配（通过name字段）
    exact_matches = []
    en_matched = set()
    cn_matched = set()
    
    # 建立中文name到索引的映射（去除空格）
    cn_name_to_idx = {}
    for orig_idx, entry in cn_complex:
        if 'name' in entry:
            cn_name = entry['name'].strip()  # 去除前后空格
            if cn_name not in cn_name_to_idx:
                cn_name_to_idx[cn_name] = []
            cn_name_to_idx[cn_name].append((orig_idx, entry))
    
    # 精确匹配
    for en_orig, en_entry in en_complex:
        en_name = en_entry.get('name', '')
        if en_name in calibrated['name']:
            expected_cn_name = calibrated['name'][en_name]
            if expected_cn_name in cn_name_to_idx:
                # 找到匹配的中文条目
                for cn_orig, cn_entry in cn_name_to_idx[expected_cn_name]:
                    if cn_orig not in cn_matched:
                        exact_matches.append((en_orig, cn_orig, en_entry, cn_entry))
                        en_matched.add(en_orig)
                        cn_matched.add(cn_orig)
                        break
    
    print(f"    name精确匹配: {len(exact_matches)} 条")
    
    # 2. 第二轮：对未匹配的物品使用type_map和序号匹配
    en_unmatched = [(orig_idx, entry) for orig_idx, entry in en_complex if orig_idx not in en_matched]
    cn_unmatched = [(orig_idx, entry) for orig_idx, entry in cn_complex if orig_idx not in cn_matched]
    
    # 按 (type, disc) 分组
    en_by_key = defaultdict(list)
    cn_by_key = defaultdict(list)
    
    for orig_idx, entry in en_unmatched:
        k = (entry.get('type', ''), entry.get('disc', None))
        en_by_key[k].append((orig_idx, entry))
    
    for orig_idx, entry in cn_unmatched:
        k = (entry.get('type', ''), entry.get('disc', None))
        cn_by_key[k].append((orig_idx, entry))
    
    # 序号匹配
    seq_matches = []
    for (en_type, disc), en_list in en_by_key.items():
        cn_type = type_map.get(en_type, en_type)
        cn_key = (cn_type, disc)
        cn_list = cn_by_key.get(cn_key, [])
        
        for idx, (en_orig, en_entry) in enumerate(en_list):
            if idx < len(cn_list):
                cn_orig, cn_entry = cn_list[idx]
                seq_matches.append((en_orig, cn_orig, en_entry, cn_entry))
    
    print(f"    序号匹配: {len(seq_matches)} 条")
    
    # 3. 合并结果
    all_matches = exact_matches + seq_matches
    
    stats = {
        'exact_name': len(exact_matches),
        'sequence': len(seq_matches),
        'total': len(all_matches)
    }
    
    return all_matches, stats


# ============================================================
# 生成翻译文件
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


def generate_items(calibrated):
    print("\n=== 生成 items_translations.json (V6) ===")
    en = load_json(os.path.join(EN_DIR, 'items.json'))
    cn = load_json(os.path.join(CN_DIR, 'items.json'))
    en_groups = {g['id']: g for g in en['result']}
    cn_groups = {g['id']: g for g in cn['result']}

    result = {}
    total_stats = {
        'simple_exact': 0,
        'simple_sequence': 0,
        'complex_exact_name': 0,
        'complex_sequence': 0
    }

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
        en_simple = [(i, e) for i, e in enumerate(en_entries) if len(e) == 1 and 'type' in e]
        en_complex = [(i, e) for i, e in enumerate(en_entries) if not (len(e) == 1 and 'type' in e)]
        cn_simple = [(i, e) for i, e in enumerate(cn_entries) if len(e) == 1 and 'type' in e]
        cn_complex = [(i, e) for i, e in enumerate(cn_entries) if not (len(e) == 1 and 'type' in e)]

        print(f"\n  处理分组: {gid}")
        print(f"    普通物品: EN={len(en_simple)}, CN={len(cn_simple)}")
        print(f"    复杂物品: EN={len(en_complex)}, CN={len(cn_complex)}")

        # 对齐普通物品（V6算法）
        simple_matches, type_map, simple_stats = align_simple_items_v6(
            en_simple, cn_simple, calibrated
        )
        
        total_stats['simple_exact'] += simple_stats['exact']
        total_stats['simple_sequence'] += simple_stats['sequence']

        # 普通物品加入结果
        for en_idx, cn_idx in simple_matches:
            en_type = en_simple[en_idx][1]['type']
            cn_type = cn_simple[cn_idx][1]['type']
            key = f"type:{en_type}"
            if key not in result:
                result[key] = {'field': 'type', 'group': gid, 'en': en_type, 'cn': cn_type}

        # 对齐复杂物品（V6算法）
        complex_matches, complex_stats = align_complex_items_v6(
            en_complex, cn_complex, type_map, calibrated
        )
        
        total_stats['complex_exact_name'] += complex_stats['exact_name']
        total_stats['complex_sequence'] += complex_stats['sequence']

        # 复杂物品加入结果
        for en_orig, cn_orig, en_entry, cn_entry in complex_matches:
            if 'type' in en_entry and 'type' in cn_entry:
                key = f"type:{en_entry['type']}"
                if key not in result:
                    result[key] = {'field': 'type', 'group': gid, 'en': en_entry['type'], 'cn': cn_entry['type']}

            if 'text' in en_entry and 'text' in cn_entry:
                key = f"text:{en_entry['text']}"
                result[key] = {
                    'field': 'text', 'group': gid,
                    'disc': en_entry.get('disc'), 'en': en_entry['text'], 'cn': cn_entry['text']
                }

            if 'name' in en_entry and 'name' in cn_entry:
                key = f"name:{en_entry['name']}"
                result[key] = {
                    'field': 'name', 'group': gid,
                    'disc': en_entry.get('disc'), 'en': en_entry['name'], 'cn': cn_entry['name'].strip()
                }

    print(f"\n  统计信息:")
    print(f"    普通物品精确匹配: {total_stats['simple_exact']}")
    print(f"    普通物品序列对齐: {total_stats['simple_sequence']}")
    print(f"    复杂物品名称精确匹配: {total_stats['complex_exact_name']}")
    print(f"    复杂物品序号匹配: {total_stats['complex_sequence']}")
    print(f"    总计: {len(result)} 条")

    save_json(result, os.path.join(OUT_DIR, 'items_translations.json'))
    return result


# ============================================================
# 验证
# ============================================================
def verify(calibrated, items):
    """使用校准数据验证对齐结果"""
    print("\n=== 验证对齐准确率 ===")
    
    # 验证type字段
    type_correct = 0
    type_total = 0
    for key, entry in items.items():
        if entry.get('field') == 'type':
            en_type = entry['en']
            cn_type = entry['cn']
            if en_type in calibrated['base_type']:
                type_total += 1
                if calibrated['base_type'][en_type] == cn_type:
                    type_correct += 1
    
    if type_total > 0:
        accuracy = type_correct / type_total * 100
        print(f"  type字段准确率: {type_correct}/{type_total} ({accuracy:.1f}%)")
    
    # 验证name字段
    name_correct = 0
    name_total = 0
    for key, entry in items.items():
        if entry.get('field') == 'name':
            en_name = entry['en']
            cn_name = entry['cn']
            if en_name in calibrated['name']:
                name_total += 1
                if calibrated['name'][en_name] == cn_name:
                    name_correct += 1
    
    if name_total > 0:
        accuracy = name_correct / name_total * 100
        print(f"  name字段准确率: {name_correct}/{name_total} ({accuracy:.1f}%)")
    
    # 验证示例
    print("\n  验证示例:")
    examples = [
        ('type:Woodsplitter', '柴斧'),
        ('type:Royal Bow', '皇家猎弓'),
        ('name:Limbsplit', '断罪'),
        ('name:Headhunter', '猎首'),
    ]
    
    for key, expected_cn in examples:
        if key in items:
            actual = items[key]['cn']
            status = '✓' if actual == expected_cn else f'✗ (期望:{expected_cn})'
            print(f"    {status} {key}: {items[key]['en']} -> {actual}")
        else:
            print(f"    ✗ {key} 未找到")


if __name__ == '__main__':
    # 加载校准数据
    print("=== 加载校准数据 ===")
    calibrated = load_calibrated_data()
    
    # 生成翻译文件
    static = generate_static()
    stats = generate_stats()
    items = generate_items(calibrated)
    
    # 验证
    verify(calibrated, items)
    print(f"\n=== 完成 ===")