"""通用 Boss 数据导入脚本（可复用）。

读取 config/boss_data/<file>.yaml，将 bosses / items / 掉率关联 upsert 到数据库。
后续新增其他 boss，只需新建对应的 YAML 数据文件，然后：
    uv run python scripts/import_boss_data.py <file>.yaml

数据文件结构见 config/boss_data/maven.yaml 顶部注释。
- 支持跨 boss 数据文件引用同一物品（items 按 name_en upsert，不重复建）
- 掉率关联按 YAML 的 drops 覆盖式同步（先删该物品的全部旧关联再按 drops 重建）
"""
from __future__ import annotations

import sys
from pathlib import Path

import yaml

from app.core.database import SessionLocal
from app.core.log import get_logger
from app.core.models import Boss, Item, ItemDrop
from app.modules.boss.dao import BossDao
from app.modules.item.dao import ItemDao
from app.modules.itemdrop.dao import ItemDropDao

logger = get_logger(__name__)

DATA_DIR = Path(__file__).resolve().parent.parent / "config" / "boss_data"


def _load_yaml(filename: str) -> dict:
    if not filename.endswith(".yaml"):
        filename += ".yaml"
    path = DATA_DIR / filename
    if not path.exists():
        logger.error("数据文件不存在: %s", path)
        sys.exit(1)
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def _upsert_boss(session, name: str, name_en: str | None, zone: str | None) -> Boss:
    boss = BossDao.get_by_name(session, name)
    if boss is None:
        boss = Boss(name=name, name_en=name_en, zone=zone)
        session.add(boss)
        session.flush()
        logger.info("新增 boss: %s", name)
    else:
        if name_en:
            boss.name_en = name_en
        if zone:
            boss.zone = zone
    return boss


def _upsert_item(session, data: dict) -> Item:
    name_en = data["name_en"]
    item = ItemDao.get_by_name_en(session, name_en)
    if item is None:
        item = Item(
            name_en=name_en,
            name_cn=data.get("name_cn"),
            item_type_en=data.get("item_type_en"),
            item_type_cn=data.get("item_type_cn"),
        )
        session.add(item)
        session.flush()
        logger.info("新增物品: %s", name_en)
    else:
        if data.get("name_cn"):
            item.name_cn = data["name_cn"]
        if data.get("item_type_en"):
            item.item_type_en = data["item_type_en"]
        if data.get("item_type_cn"):
            item.item_type_cn = data["item_type_cn"]
    return item


def _sync_drops(session, item: Item, drops: list, boss_map: dict) -> None:
    """按 YAML drops 覆盖式同步该物品的掉落关联。"""
    # 先删旧关联
    for old in ItemDropDao.list_by_item(session, item.item_uuid):
        session.delete(old)
    session.flush()
    for drop in drops or []:
        source = drop.get("drop_source", "boss")
        boss_uuid = None
        if source == "boss":
            boss_name = drop.get("boss")
            if not boss_name:
                logger.warning("boss 来源缺 boss 名: %s", item.name_en)
                continue
            boss = boss_map.get(boss_name)
            if boss is None:
                logger.warning("boss 不存在: %s", boss_name)
                continue
            boss_uuid = boss.boss_uuid
        rate = drop.get("drop_rate") or None
        session.add(ItemDrop(
            item_uuid=item.item_uuid,
            drop_source=source,
            boss_uuid=boss_uuid,
            drop_rate=rate,
            drop_rate_confidence="estimate" if rate else None,
            drop_item_level=drop.get("drop_item_level"),
            note=drop.get("note"),
        ))
        logger.info("  掉落: %s -> %s (rate=%s)", item.name_en, boss_name or source, rate)


def main(filename: str) -> None:
    data = _load_yaml(filename)
    with SessionLocal() as session:
        # 1. upsert bosses
        boss_map: dict[str, Boss] = {}
        for b in data.get("bosses", []):
            boss = _upsert_boss(session, b["name"], b.get("name_en"), b.get("zone"))
            boss_map[b["name"]] = boss
        session.flush()

        # 2. upsert items + sync drops
        for item_data in data.get("items", []):
            item = _upsert_item(session, item_data)
            _sync_drops(session, item, item_data.get("drops"), boss_map)

        session.commit()
        logger.info("导入完成: %s（boss=%s, items=%s）",
                    filename, len(boss_map), len(data.get("items", [])))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: uv run python scripts/import_boss_data.py <data_file>.yaml")
        sys.exit(1)
    main(sys.argv[1])
