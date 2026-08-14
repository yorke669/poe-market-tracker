"""物品掉率来源模块数据访问层（DAO）。

对应 item_drops 表，仅做数据访问。
"""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.models import ItemDrop


class ItemDropDao:
    """物品掉率来源表 DAO。"""

    @staticmethod
    def list_all(session: Session) -> list[ItemDrop]:
        return list(session.scalars(select(ItemDrop).order_by(ItemDrop.id)))

    @staticmethod
    def get_by_id(session: Session, drop_id: int) -> ItemDrop | None:
        return session.get(ItemDrop, drop_id)

    @staticmethod
    def list_by_item(session: Session, item_uuid: str) -> list[ItemDrop]:
        return list(session.scalars(select(ItemDrop).where(ItemDrop.item_uuid == item_uuid)))

    @staticmethod
    def list_by_boss(session: Session, boss_uuid: str) -> list[ItemDrop]:
        return list(session.scalars(select(ItemDrop).where(ItemDrop.boss_uuid == boss_uuid)))

    @staticmethod
    def add(session: Session, drop: ItemDrop) -> ItemDrop:
        session.add(drop)
        session.flush()
        return drop
