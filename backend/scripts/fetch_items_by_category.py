"""
按类别从 poe.ninja 获取物品数据，每个类别保存为单独的 YAML 文件。

用法:
  cd backend && uv run python scripts/fetch_items_by_category.py          # 获取所有类别
  cd backend && uv run python scripts/fetch_items_by_category.py Currency  # 获取指定类别
"""

import hashlib
import json
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

import yaml

BASE = "https://poe.ninja"
CONFIG_PATH = Path("config/item_data/categories.yaml")
OUTPUT_DIR = Path("config/item_data_1")


def load_categories() -> dict:
    """加载类别配置。"""
    with open(CONFIG_PATH, encoding="utf-8") as f:
        return yaml.safe_load(f)


def gen_uuid(name: str, variant: str = "") -> str:
    """生成 UUID。"""
    return hashlib.md5((name + variant).encode()).hexdigest()


def fetch_json(url: str) -> dict:
    """获取 JSON 数据。"""
    req = urllib.request.Request(url, headers={"User-Agent": "POE-Items-Generator/1.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read())


def id_to_name(item_id: str) -> str:
    """将 id 转换为可读名称（如 deafening-essence-of-doubt → Deafening Essence of Doubt）。"""
    return item_id.replace("-", " ").title()


def process_currency_line(line: dict, icon_map: dict, type_en: str, type_cn: str) -> dict:
    """处理 Currency 类型的数据行。"""
    # 优先使用 currencyTypeName，其次 name，最后 id
    name = line.get("currencyTypeName") or line.get("name", "")
    item_id = line.get("id", "")
    details_id = line.get("detailsId", "") or item_id

    # 如果 name 为空，使用 id 转换
    if not name and item_id:
        name = id_to_name(item_id)

    icon = icon_map.get(name, "") or icon_map.get(item_id, "")

    return {
        "item_uuid": gen_uuid(name or item_id),
        "name_en": name,
        "name_cn": "",  # 中文名需要后续补充
        "item_type_en": type_en,
        "item_type_cn": type_cn,
        "category": "currency",
        "base_type": None,
        "variant": None,
        "icon_url": icon,
        "details_id": details_id,
    }


def process_item_line(line: dict, type_en: str, type_cn: str) -> dict:
    """处理 Item 类型的数据行。"""
    name = line.get("name", "")
    base_type = line.get("baseType", "")
    variant = line.get("variant", "")
    icon = line.get("icon", "")
    details_id = line.get("detailsId", "")

    # 额外字段（用于后续查询筛选）
    level_required = line.get("levelRequired")  # 物品等级要求
    gem_level = line.get("gemLevel")  # 技能石等级
    gem_quality = line.get("gemQuality")  # 技能石品质
    corrupted = line.get("corrupted")  # 是否腐化
    item_class = line.get("itemClass")  # 物品类别 ID
    item_type = line.get("itemType", "")  # 物品类型（如 One Handed Sword）

    return {
        "item_uuid": gen_uuid(name, variant),
        "name_en": name,
        "name_cn": "",  # 中文名需要后续补充
        "item_type_en": type_en,
        "item_type_cn": type_cn,
        "category": "item",
        "base_type": base_type or None,
        "variant": variant or None,  # 词缀类型（Shaper/Elder/21/20c 等）
        "icon_url": icon,
        "details_id": details_id,
        # 额外字段
        "level_required": level_required,
        "gem_level": gem_level,
        "gem_quality": gem_quality,
        "corrupted": corrupted,
        "item_class": item_class,
        "item_type": item_type or None,
    }


def fetch_exchange_type(league: str, type_en: str, type_cn: str) -> list[dict]:
    """获取 Exchange 端点数据。"""
    url = f"{BASE}/poe1/api/economy/exchange/current/overview?league={league}&type={type_en}"
    print(f"    请求: {url}")

    data = fetch_json(url)
    lines = data.get("lines", [])

    # 构建 icon 映射
    icon_map = {}
    for d in data.get("currencyDetails", []):
        icon_map[d.get("name", "")] = d.get("icon", "")

    items = []
    for line in lines:
        item = process_currency_line(line, icon_map, type_en, type_cn)
        items.append(item)

    return items


def fetch_stash_currency_type(league: str, type_en: str, type_cn: str) -> list[dict]:
    """获取 Stash Currency 端点数据。"""
    url = f"{BASE}/poe1/api/economy/stash/current/currency/overview?league={league}&type={type_en}"
    print(f"    请求: {url}")

    data = fetch_json(url)
    lines = data.get("lines", [])

    # 构建 icon 映射
    icon_map = {}
    for d in data.get("currencyDetails", []):
        icon_map[d.get("name", "")] = d.get("icon", "")

    items = []
    for line in lines:
        item = process_currency_line(line, icon_map, type_en, type_cn)
        items.append(item)

    return items


def fetch_stash_item_type(league: str, type_en: str, type_cn: str) -> list[dict]:
    """获取 Stash Item 端点数据。"""
    url = f"{BASE}/poe1/api/economy/stash/current/item/overview?league={league}&type={type_en}"
    print(f"    请求: {url}")

    data = fetch_json(url)
    lines = data.get("lines", [])

    items = []
    for line in lines:
        item = process_item_line(line, type_en, type_cn)
        items.append(item)

    return items


def save_category_yaml(type_en: str, items: list[dict], league: str) -> None:
    """保存类别 YAML 文件。"""
    output = {
        "meta": {
            "league": league,
            "item_type": type_en,
            "source": "poe.ninja",
            "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "total_items": len(items),
        },
        "items": items,
    }

    out_path = OUTPUT_DIR / f"{type_en.lower()}.yaml"
    with open(out_path, "w", encoding="utf-8") as f:
        yaml.dump(output, f, allow_unicode=True, default_flow_style=False, sort_keys=False)

    print(f"    -> 保存到: {out_path} ({len(items)} 个物品)")


def main():
    print("=== 按类别获取 poe.ninja 物品数据 ===\n")

    # 加载配置
    config = load_categories()
    league = config["meta"]["league"]

    # 获取要处理的类别
    filter_type = sys.argv[1] if len(sys.argv) > 1 else None

    if filter_type:
        print(f"模式: 仅获取 {filter_type}\n")
    else:
        print(f"模式: 获取所有类别\n")

    total_items = 0
    total_types = 0

    # 1. Exchange 端点
    print("[1/3] Exchange 端点")
    for type_cfg in config["exchange"]["types"]:
        type_en = type_cfg["name"]
        type_cn = type_cfg["name_cn"]

        if filter_type and type_en != filter_type:
            continue

        print(f"  [{type_en}] {type_cn}")
        try:
            items = fetch_exchange_type(league, type_en, type_cn)
            save_category_yaml(type_en, items, league)
            total_items += len(items)
            total_types += 1
            time.sleep(0.5)  # 避免请求过快
        except Exception as e:
            print(f"    -> 错误: {e}")

    # 2. Stash Currency 端点
    print("\n[2/3] Stash Currency 端点")
    for type_cfg in config["stash_currency"]["types"]:
        type_en = type_cfg["name"]
        type_cn = type_cfg["name_cn"]

        if filter_type and type_en != filter_type:
            continue

        print(f"  [{type_en}] {type_cn}")
        try:
            items = fetch_stash_currency_type(league, type_en, type_cn)
            save_category_yaml(type_en, items, league)
            total_items += len(items)
            total_types += 1
            time.sleep(0.5)
        except Exception as e:
            print(f"    -> 错误: {e}")

    # 3. Stash Item 端点
    print("\n[3/3] Stash Item 端点")
    for type_cfg in config["stash_item"]["types"]:
        type_en = type_cfg["name"]
        type_cn = type_cfg["name_cn"]

        if filter_type and type_en != filter_type:
            continue

        print(f"  [{type_en}] {type_cn}")
        try:
            items = fetch_stash_item_type(league, type_en, type_cn)
            save_category_yaml(type_en, items, league)
            total_items += len(items)
            total_types += 1
            time.sleep(0.5)
        except Exception as e:
            print(f"    -> 错误: {e}")

    print(f"\n=== 完成 ===")
    print(f"总计: {total_types} 个类别, {total_items} 个物品")
    print(f"输出目录: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()