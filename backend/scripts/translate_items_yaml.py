"""
使用 item.json 对照表补齐 YAML 文件中的中文名称。

用法: cd backend && uv run python scripts/translate_items_yaml.py
"""

import json
import sys
from pathlib import Path

import yaml

ZH_EN_PATH = Path("config/zh-en/item.json")
ITEM_DATA_DIR = Path("config/item_data")


def load_zh_en_map() -> tuple[dict[str, str], dict[str, str]]:
    """加载中英文对照表，返回 (原始映射, 小写映射)。"""
    with open(ZH_EN_PATH, encoding="utf-8") as f:
        raw_map = json.load(f)
    # 创建小写映射
    lower_map = {k.lower(): v for k, v in raw_map.items()}
    return raw_map, lower_map


def translate_yaml(yaml_path: Path, zh_en_map: dict[str, str], lower_map: dict[str, str]) -> tuple[int, int]:
    """翻译单个 YAML 文件，返回 (匹配数, 总数)。"""
    with open(yaml_path, encoding="utf-8") as f:
        data = yaml.safe_load(f)

    items = data.get("items", [])
    matched = 0

    for item in items:
        name_en = item.get("name_en", "")
        base_type = item.get("base_type", "")
        item_type_en = item.get("item_type_en", "")

        # 1. 优先匹配 name_en
        if name_en:
            # 精确匹配
            if name_en in zh_en_map:
                item["name_cn"] = zh_en_map[name_en]
                matched += 1
                continue
            # 小写匹配
            name_lower = name_en.lower()
            if name_lower in lower_map:
                item["name_cn"] = lower_map[name_lower]
                matched += 1
                continue

        # 2. 对于星团珠宝等，匹配 base_type
        if base_type and item_type_en in ["ClusterJewel", "ForbiddenJewel"]:
            if base_type in zh_en_map:
                item["name_cn"] = zh_en_map[base_type]
                matched += 1
                continue
            base_lower = base_type.lower()
            if base_lower in lower_map:
                item["name_cn"] = lower_map[base_lower]
                matched += 1
                continue

    # 保存
    with open(yaml_path, "w", encoding="utf-8") as f:
        yaml.dump(data, f, allow_unicode=True, default_flow_style=False, sort_keys=False)

    return matched, len(items)


def main():
    print("=== 补齐物品中文名称 ===\n")

    # 加载对照表
    print(f"[1/2] 加载 {ZH_EN_PATH}...")
    zh_en_map, lower_map = load_zh_en_map()
    print(f"  -> 共 {len(zh_en_map)} 条对照")

    # 遍历 YAML 文件
    print(f"\n[2/2] 处理 YAML 文件...")
    yaml_files = sorted(ITEM_DATA_DIR.glob("*.yaml"))
    yaml_files = [f for f in yaml_files if f.name != "categories.yaml"]

    total_matched = 0
    total_items = 0

    for yaml_path in yaml_files:
        matched, count = translate_yaml(yaml_path, zh_en_map, lower_map)
        total_matched += matched
        total_items += count
        if matched > 0:
            print(f"  {yaml_path.name}: {matched}/{count} 匹配")

    print(f"\n=== 完成 ===")
    print(f"总计: {total_matched}/{total_items} 匹配 ({total_matched/total_items*100:.1f}%)")


if __name__ == "__main__":
    main()