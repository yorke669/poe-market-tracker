"""
从 item_data 目录的 YAML 文件中提取中英文对照关系。

提取内容：
- name_en: name_cn
- item_type_en: item_type_cn
- base_type: base_type_cn（需要从对照表补充）

输出到 item_data_cn 目录。
"""

import json
import sys
from collections import defaultdict
from pathlib import Path

import yaml

ITEM_DATA_DIR = Path("config/item_data")
OUTPUT_DIR = Path("config/item_data_cn")
ZH_EN_PATH = Path("config/zh-en/item.json")


def load_zh_en_map() -> dict[str, str]:
    """加载中英文对照表。"""
    if ZH_EN_PATH.exists():
        with open(ZH_EN_PATH, encoding="utf-8") as f:
            return json.load(f)
    return {}


def extract_from_yaml(yaml_path: Path) -> tuple[dict, dict, dict]:
    """从 YAML 文件提取对照关系（包括未翻译的）。"""
    with open(yaml_path, encoding="utf-8") as f:
        data = yaml.safe_load(f)

    items = data.get("items", [])

    name_map = {}
    type_map = {}
    base_type_set = set()  # 使用 set 避免重复

    for item in items:
        # name_en: name_cn（包括未翻译的，name_cn 为空字符串）
        name_en = item.get("name_en", "")
        name_cn = item.get("name_cn", "")
        if name_en:
            name_map[name_en] = name_cn  # 即使为空也保存

        # item_type_en: item_type_cn
        item_type_en = item.get("item_type_en", "")
        item_type_cn = item.get("item_type_cn", "")
        if item_type_en:
            type_map[item_type_en] = item_type_cn

        # base_type: base_type_cn（包括复合值）
        base_type = item.get("base_type", "")
        if base_type:
            base_type_set.add(base_type)

    # 转换为字典
    base_type_map = {k: "" for k in base_type_set}

    return name_map, type_map, base_type_map


def main():
    print("=== 提取中英文对照关系 ===\n")

    # 创建输出目录
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # 加载对照表
    zh_en_map = load_zh_en_map()
    print(f"加载对照表: {len(zh_en_map)} 条")

    # 遍历 YAML 文件
    yaml_files = sorted(ITEM_DATA_DIR.glob("*.yaml"))
    yaml_files = [f for f in yaml_files if f.name != "categories.yaml"]

    all_name_map = {}
    all_type_map = {}
    all_base_type_map = {}

    for yaml_path in yaml_files:
        name_map, type_map, base_type_map = extract_from_yaml(yaml_path)
        all_name_map.update(name_map)
        all_type_map.update(type_map)
        all_base_type_map.update(base_type_map)

    # 补充 base_type_cn
    base_type_cn_map = {}
    for base_type in all_base_type_map:
        if base_type in zh_en_map:
            base_type_cn_map[base_type] = zh_en_map[base_type]
        else:
            # 尝试小写匹配
            base_lower = base_type.lower()
            matched = False
            for k, v in zh_en_map.items():
                if k.lower() == base_lower:
                    base_type_cn_map[base_type] = v
                    matched = True
                    break
            # 即使没有匹配到中文，也要保存（值为空字符串）
            if not matched:
                base_type_cn_map[base_type] = ""

    print(f"\n提取结果:")
    print(f"  name_en: {len(all_name_map)} 条")
    print(f"  item_type_en: {len(all_type_map)} 条")
    print(f"  base_type: {len(base_type_cn_map)} 条")

    # 保存
    with open(OUTPUT_DIR / "name_cn.json", "w", encoding="utf-8") as f:
        json.dump(all_name_map, f, ensure_ascii=False, indent=2)
    print(f"\n保存: {OUTPUT_DIR}/name_cn.json")

    with open(OUTPUT_DIR / "item_type_cn.json", "w", encoding="utf-8") as f:
        json.dump(all_type_map, f, ensure_ascii=False, indent=2)
    print(f"保存: {OUTPUT_DIR}/item_type_cn.json")

    with open(OUTPUT_DIR / "base_type_cn.json", "w", encoding="utf-8") as f:
        json.dump(base_type_cn_map, f, ensure_ascii=False, indent=2)
    print(f"保存: {OUTPUT_DIR}/base_type_cn.json")

    # 打印示例
    print("\n=== 示例 ===")
    print("\nname_cn.json (前 5 条):")
    for i, (k, v) in enumerate(list(all_name_map.items())[:5]):
        print(f"  {k} -> {v}")

    print("\nitem_type_cn.json:")
    for k, v in all_type_map.items():
        print(f"  {k} -> {v}")

    print("\nbase_type_cn.json (前 10 条):")
    for i, (k, v) in enumerate(list(base_type_cn_map.items())[:10]):
        print(f"  {k} -> {v}")


if __name__ == "__main__":
    main()