"""
将 item_data 目录下的所有 YAML 文件导入 items 表。

用法:
  cd backend && uv run python scripts/import_items_by_category.py          # 导入所有类别
  cd backend && uv run python scripts/import_items_by_category.py Currency  # 导入指定类别
"""

import sys
from pathlib import Path

import yaml
from sqlalchemy import select

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.core.database import SessionLocal
from app.core.models import Item

ITEM_DATA_DIR = Path("config/item_data")


def load_yaml(path: Path) -> dict:
    """加载 YAML 文件。"""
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


def import_yaml_file(yaml_path: Path, session) -> tuple[int, int]:
    """导入单个 YAML 文件，返回 (插入数, 更新数)。"""
    yaml_data = load_yaml(yaml_path)
    items = yaml_data.get("items", [])
    item_type = yaml_data.get("meta", {}).get("item_type", "Unknown")

    inserted = 0
    updated = 0

    for item_data in items:
        item_dict = build_item_dict(item_data)
        item_uuid = item_dict["item_uuid"]
        name_en = item_dict["name_en"]

        # 检查 item_uuid 是否已存在
        existing = session.execute(
            select(Item).where(Item.item_uuid == item_uuid)
        ).scalar_one_or_none()

        if existing:
            # 更新
            for key, value in item_dict.items():
                if key != "item_uuid" and value is not None:
                    setattr(existing, key, value)
            updated += 1
        else:
            # 检查 name_en 是否已存在
            existing_by_name = session.execute(
                select(Item).where(Item.name_en == name_en)
            ).scalar_one_or_none()

            if existing_by_name:
                # name_en 冲突，加后缀
                variant = item_dict.get("variant")
                if variant:
                    new_name = f"{name_en} ({variant})"
                else:
                    new_name = f"{name_en} (alt)"

                # 确保新名称不冲突
                counter = 1
                final_name = new_name
                while session.execute(select(Item).where(Item.name_en == final_name)).scalar_one_or_none():
                    final_name = f"{new_name} #{counter}"
                    counter += 1

                item_dict["name_en"] = final_name

            # 插入
            new_item = Item(**item_dict)
            session.add(new_item)
            inserted += 1

    return inserted, updated


def main():
    print("=== 导入物品数据到 items 表 ===\n")

    # 获取要导入的文件
    filter_type = sys.argv[1] if len(sys.argv) > 1 else None

    if filter_type:
        yaml_files = [ITEM_DATA_DIR / f"{filter_type.lower()}.yaml"]
        print(f"模式: 仅导入 {filter_type}\n")
    else:
        yaml_files = sorted(ITEM_DATA_DIR.glob("*.yaml"))
        yaml_files = [f for f in yaml_files if f.name != "categories.yaml"]
        print(f"模式: 导入所有类别\n")

    total_inserted = 0
    total_updated = 0

    session = SessionLocal()
    try:
        for yaml_path in yaml_files:
            if not yaml_path.exists():
                print(f"[跳过] {yaml_path.name} 不存在")
                continue

            print(f"[导入] {yaml_path.name}...")
            try:
                inserted, updated = import_yaml_file(yaml_path, session)
                total_inserted += inserted
                total_updated += updated
                print(f"  -> 插入: {inserted}, 更新: {updated}")

                # 每 1000 条提交一次
                if total_inserted % 1000 == 0:
                    session.commit()
            except Exception as e:
                print(f"  -> 错误: {e}")
                session.rollback()

        # 最终提交
        session.commit()

    finally:
        session.close()

    print(f"\n=== 完成 ===")
    print(f"总计: 插入 {total_inserted}, 更新 {total_updated}")


if __name__ == "__main__":
    main()