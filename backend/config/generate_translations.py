#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成 POE 中英文对照文件
- static.json: 按 id 匹配
- stats.json: 按 id 匹配
- items.json: 按 type 映射 + (type, disc) 分组内序号匹配
"""

import json
import os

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

        # 分组 label
        en_label = en_group.get('label', '')
        cn_label = cn_group.get('label', '')
        if en_label and cn_label:
            key = f"{gid}.label"
            result[key] = {
                'id': gid,
                'group': gid,
                'field': 'label',
                'en': en_label,
                'cn': cn_label
            }

        # 条目按 id 匹配
        en_entries = {e['id']: e for e in en_group['entries'] if 'id' in e}
        cn_entries = {e['id']: e for e in cn_group['entries'] if 'id' in e}

        for eid, en_entry in en_entries.items():
            if eid not in cn_entries:
                continue
            cn_entry = cn_entries[eid]
            en_text = en_entry.get('text', '')
            cn_text = cn_entry.get('text', '')
            if en_text and cn_text:
                key = f"{gid}.{eid}"
                result[key] = {
                    'id': eid,
                    'group': gid,
                    'field': 'text',
                    'en': en_text,
                    'cn': cn_text
                }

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

        # 分组 label
        en_label = en_group.get('label', '')
        cn_label = cn_group.get('label', '')
        if en_label and cn_label:
            key = f"{gid}.label"
            result[key] = {
                'id': gid,
                'group': gid,
                'field': 'label',
                'en': en_label,
                'cn': cn_label
            }

        # 条目按 id 匹配
        en_entries = {e['id']: e for e in en_group['entries'] if 'id' in e}
        cn_entries = {e['id']: e for e in cn_group['entries'] if 'id' in e}

        for eid, en_entry in en_entries.items():
            if eid not in cn_entries:
                continue
            cn_entry = cn_entries[eid]
            en_text = en_entry.get('text', '')
            cn_text = cn_entry.get('text', '')
            if en_text and cn_text:
                key = f"{gid}.{eid}"
                result[key] = {
                    'id': eid,
                    'group': gid,
                    'field': 'text',
                    'en': en_text,
                    'cn': cn_text
                }

    save_json(result, os.path.join(OUT_DIR, 'stats_translations.json'))
    return result


# ============================================================
# 3. items.json: 按 type 映射 + (type, disc) 分组内序号匹配
# ============================================================
def generate_items():
    print("\n=== 生成 items_translations.json ===")
    en = load_json(os.path.join(EN_DIR, 'items.json'))
    cn = load_json(os.path.join(CN_DIR, 'items.json'))

    en_groups = {g['id']: g for g in en['result']}
    cn_groups = {g['id']: g for g in cn['result']}

    result = {}
    stats = {'matched': 0, 'unmatched_en': 0, 'unmatched_cn': 0, 'type_map': 0}

    for gid, en_group in en_groups.items():
        if gid not in cn_groups:
            continue
        cn_group = cn_groups[gid]

        # 分组 label
        en_label = en_group.get('label', '')
        cn_label = cn_group.get('label', '')
        if en_label and cn_label:
            key = f"label:{en_label}"
            result[key] = {
                'field': 'label',
                'group': gid,
                'en': en_label,
                'cn': cn_label
            }

        en_entries = en_group['entries']
        cn_entries = cn_group['entries']

        # 第一步：建立基础类型映射（普通物品，只有 type 字段）
        en_simple_types = [e['type'] for e in en_entries if len(e) == 1 and 'type' in e]
        cn_simple_types = [e['type'] for e in cn_entries if len(e) == 1 and 'type' in e]

        # 按顺序建立映射（取较短的长度）
        type_map = {}
        for en_t, cn_t in zip(en_simple_types, cn_simple_types):
            type_map[en_t] = cn_t

        stats['type_map'] += len(type_map)

        # 普通物品直接加入对照
        for en_t, cn_t in type_map.items():
            key = f"type:{en_t}"
            result[key] = {
                'field': 'type',
                'group': gid,
                'en': en_t,
                'cn': cn_t
            }
            stats['matched'] += 1

        # 第二步：按 (type, disc) 分组，在子组内按序号匹配
        # 收集所有非普通物品
        en_complex = [e for e in en_entries if not (len(e) == 1 and 'type' in e)]
        cn_complex = [e for e in cn_entries if not (len(e) == 1 and 'type' in e)]

        # 按 (type, disc) 分组
        en_by_key = {}
        cn_by_key = {}

        for e in en_complex:
            t = e.get('type', '')
            d = e.get('disc', None)
            k = (t, d)
            en_by_key.setdefault(k, []).append(e)

        for e in cn_complex:
            t = e.get('type', '')
            d = e.get('disc', None)
            k = (t, d)
            cn_by_key.setdefault(k, []).append(e)

        # 匹配：用 type_map 把英文 type 转成中文 type，然后找对应的中文组
        for (en_type, disc), en_list in en_by_key.items():
            cn_type = type_map.get(en_type, en_type)
            cn_key = (cn_type, disc)
            cn_list = cn_by_key.get(cn_key, [])

            # 按序号匹配
            for i, en_entry in enumerate(en_list):
                if i >= len(cn_list):
                    stats['unmatched_en'] += 1
                    continue
                cn_entry = cn_list[i]

                # type 对照
                en_t = en_entry.get('type', '')
                cn_t = cn_entry.get('type', '')
                if en_t and cn_t and f"type:{en_t}" not in result:
                    result[f"type:{en_t}"] = {
                        'field': 'type',
                        'group': gid,
                        'en': en_t,
                        'cn': cn_t
                    }
                    stats['matched'] += 1

                # text 对照
                en_text = en_entry.get('text', '')
                cn_text = cn_entry.get('text', '')
                if en_text and cn_text:
                    result[f"text:{en_text}"] = {
                        'field': 'text',
                        'group': gid,
                        'disc': disc,
                        'en': en_text,
                        'cn': cn_text
                    }
                    stats['matched'] += 1

                # name 对照
                en_name = en_entry.get('name', '')
                cn_name = cn_entry.get('name', '')
                if en_name and cn_name:
                    result[f"name:{en_name}"] = {
                        'field': 'name',
                        'group': gid,
                        'disc': disc,
                        'en': en_name,
                        'cn': cn_name
                    }
                    stats['matched'] += 1

        # 统计未匹配的中文条目
        for (cn_type, disc), cn_list in cn_by_key.items():
            # 反向找英文 type
            en_type = None
            for et, ct in type_map.items():
                if ct == cn_type:
                    en_type = et
                    break
            if en_type is None:
                en_type = cn_type
            en_key = (en_type, disc)
            en_list = en_by_key.get(en_key, [])
            if len(cn_list) > len(en_list):
                stats['unmatched_cn'] += len(cn_list) - len(en_list)

    print(f"  统计: 匹配 {stats['matched']} 条, 类型映射 {stats['type_map']} 个, "
          f"英文未匹配 {stats['unmatched_en']} 条, 中文未匹配 {stats['unmatched_cn']} 条")

    save_json(result, os.path.join(OUT_DIR, 'items_translations.json'))
    return result


# ============================================================
# 验证用户提到的示例
# ============================================================
def verify_examples():
    print("\n=== 验证用户提到的示例 ===")
    items = load_json(os.path.join(OUT_DIR, 'items_translations.json'))
    static = load_json(os.path.join(OUT_DIR, 'static_translations.json'))
    stats = load_json(os.path.join(OUT_DIR, 'stats_translations.json'))

    examples = [
        ('items', 'type:Electroshock Scroll'),
        ('items', 'type:Divine Ire'),
        ('items', 'text:Divine Ire of Holy Lightning'),
        ('items', 'type:Viridian Jewel'),
        ('items', 'text:Spirit Guards Viridian Jewel'),
        ('items', 'name:Spirit Guards'),
    ]

    all_data = {'items': items, 'static': static, 'stats': stats}

    for source, key in examples:
        data = all_data[source]
        if key in data:
            entry = data[key]
            print(f"  ✓ {key}")
            print(f"    en: {entry['en']}")
            print(f"    cn: {entry['cn']}")
        else:
            # 模糊搜索
            matches = {k: v for k, v in data.items() if key.split(':')[-1] in str(v)}
            if matches:
                print(f"  ~ {key} (模糊匹配):")
                for k, v in list(matches.items())[:2]:
                    print(f"    {k}: en={v['en']}, cn={v['cn']}")
            else:
                print(f"  ✗ {key} 未找到")

    # 验证 disc:alt_x
    print("\n  disc=alt_x 示例:")
    altx_items = {k: v for k, v in items.items() if v.get('disc') == 'alt_x'}
    print(f"    共 {len(altx_items)} 条 alt_x 对照")
    for k, v in list(altx_items.items())[:3]:
        print(f"    {k}: en={v['en']}, cn={v['cn']}")


if __name__ == '__main__':
    generate_static()
    generate_stats()
    generate_items()
    verify_examples()
    print("\n=== 完成 ===")
