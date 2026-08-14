"""物品库模块数据访问层（DAO）。

对应 items 表，仅做数据访问，不含业务判断。
"""
from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.models import Item


class ItemDao:
    """物品库表 DAO。"""

    @staticmethod
    def list_all(session: Session) -> list[Item]:
        return list(session.scalars(select(Item).order_by(Item.id)))

    @staticmethod
    def get_by_id(session: Session, item_id: int) -> Item | None:
        return session.get(Item, item_id)

    @staticmethod
    def get_by_uuid(session: Session, item_uuid: str) -> Item | None:
        return session.scalar(select(Item).where(Item.item_uuid == item_uuid))

    @staticmethod
    def get_by_name_en(session: Session, name_en: str) -> Item | None:
        return session.scalar(select(Item).where(Item.name_en == name_en))

    @staticmethod
    def add(session: Session, item: Item) -> Item:
        session.add(item)
        session.flush()  # 获取 item_uuid
        return item

    @staticmethod
    def count_items(
        session: Session,
        name_cn: str | None = None,
        name_en: str | None = None,
        item_type_en: str | None = None,
        check_status: str | None = None,
    ) -> int:
        """统计符合条件的物品总数。"""
        query = select(func.count()).select_from(Item)

        # 筛选条件
        if name_cn:
            query = query.where(Item.name_cn.ilike(f"%{name_cn}%"))
        if name_en:
            query = query.where(Item.name_en.ilike(f"%{name_en}%"))
        if item_type_en:
            query = query.where(Item.item_type_en == item_type_en)
        if check_status:
            if check_status == "none":
                query = query.where(Item.check_status_en.is_(None))
            else:
                query = query.where(Item.check_status_en == check_status)

        return session.scalar(query) or 0

    @staticmethod
    def list_items(
        session: Session,
        page: int = 1,
        page_size: int = 20,
        name_cn: str | None = None,
        name_en: str | None = None,
        item_type_en: str | None = None,
        check_status: str | None = None,
    ) -> list[Item]:
        """分页查询物品列表。"""
        query = select(Item)

        # 筛选条件
        if name_cn:
            query = query.where(Item.name_cn.ilike(f"%{name_cn}%"))
        if name_en:
            query = query.where(Item.name_en.ilike(f"%{name_en}%"))
        if item_type_en:
            query = query.where(Item.item_type_en == item_type_en)
        if check_status:
            if check_status == "none":
                query = query.where(Item.check_status_en.is_(None))
            else:
                query = query.where(Item.check_status_en == check_status)

        # 排序和分页
        query = query.order_by(Item.id)
        offset = (page - 1) * page_size
        query = query.offset(offset).limit(page_size)

        return list(session.scalars(query))

    @staticmethod
    def get_type_stats(session: Session) -> list[ItemTypeStatsRsp]:
        """获取物品类型统计（所有数据）。"""
        from app.modules.item.dto import ItemTypeStatsRsp

        query = (
            select(Item.item_type_en, func.count().label("count"))
            .where(Item.item_type_en.isnot(None))
            .group_by(Item.item_type_en)
            .order_by(Item.item_type_en)
        )

        results = session.execute(query).all()
        return [ItemTypeStatsRsp(item_type_en=row[0], count=row[1]) for row in results]
