"""
将 items_allflame.yaml 数据导入 items 表。

策略：
1. 先查询所有已存在的 item_uuid 和 name_en
2. 对于每个物品：
   - 如果 item_uuid 已存在 → 更新
   - 如果 name_en 已存在 → name_en 加上 variant 后缀后插入
   - 否则 → 直接插入

用法: cd backend && uv run python scripts/import_items_yaml.py
"""

import sys
from pathlib import Path

import yaml
from sqlalchemy import select

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.core.database import SessionLocal
from app.core.models import Item


def load_yaml(path: str = "config/items_allflame.yaml") -> dict:
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def build_item_dict(item_data: dict) -> dict:
    """将 YAML 数据转换为数据库字段字典。"""
    return {
        "item_uuid": item_data["item_uuid"],
        "name_en": item_data["name_en"],
        "name_cn": item_data.get("name_cn") or None,
        "item_type_en": item_data.get("item_type_en") or None,
        "item_type_cn": item_data.get("item_type_cn") or None,
        "category": item_data.get("category") or None,
        "base_type": item_data.get("base_type") or None,
        "variant": item_data.get("variant") or None,
        "icon_url": item_data.get("icon_url") or None,
        "details_id": item_data.get("details_id") or None,
    }


def import_items(yaml_data: dict) -> tuple[int, int]:
    """导入物品数据，返回 (插入数, 更新数)。"""
    items = yaml_data.get("items", [])
    inserted = 0
    updated = 0

    session = SessionLocal()
    try:
        # 1. 查询所有已存在的 item_uuid 和 name_en
        existing_uuids = set()
        existing_names = {}  # name_en -> Item

        result = session.execute(select(Item))
        for item in result.scalars().all():
            existing_uuids.add(item.item_uuid)
            existing_names[item.name_en] = item

        print(f"  数据库已有 {len(existing_uuids)} 条记录")

        # 2. 遍历 YAML 数据
        for item_data in items:
            item_dict = build_item_dict(item_data)
            item_uuid = item_dict["item_uuid"]
            name_en = item_dict["name_en"]
            variant = item_dict.get("variant")

            # 检查 item_uuid 是否已存在
            if item_uuid in existing_uuids:
                # 更新
                existing = session.execute(
                    select(Item).where(Item.item_uuid == item_uuid)
                ).scalar_one_or_none()
                if existing:
                    for key, value in item_dict.items():
                        if key != "item_uuid" and value is not None:
                            setattr(existing, key, value)
                    updated += 1
                continue

            # 检查 name_en 是否已存在
            if name_en in existing_names:
                # name_en 冲突，加后缀
                if variant:
                    new_name = f"{name_en} ({variant})"
                else:
                    new_name = f"{name_en} (alt)"

                # 确保新名称也不冲突
                counter = 1
                final_name = new_name
                while final_name in existing_names:
                    final_name = f"{new_name} #{counter}"
                    counter += 1

                item_dict["name_en"] = final_name
                existing_names[final_name] = None  # 占位

            # 插入新记录
            new_item = Item(**item_dict)
            session.add(new_item)
            existing_uuids.add(item_uuid)
            existing_names[item_dict["name_en"]] = new_item
            inserted += 1

            # 每 500 条提交一次
            if inserted % 500 == 0:
                session.commit()
                print(f"  已处理 {inserted} 条...")

        # 最终提交
        session.commit()

    finally:
        session.close()

    return inserted, updated


def main():
    print("=== 导入物品数据到 items 表 ===\n")

    # 加载 YAML
    yaml_path = "config/items_allflame.yaml"
    print(f"[1/2] 加载 {yaml_path}...")
    yaml_data = load_yaml(yaml_path)
    total = yaml_data.get("meta", {}).get("total_items", 0)
    print(f"  -> 共 {total} 个物品")

    # 导入
    print(f"[2/2] 导入数据库...")
    inserted, updated = import_items(yaml_data)
    print(f"  -> 插入: {inserted}, 更新: {updated}")

    print("\n完成！")


if __name__ == "__main__":
    main()