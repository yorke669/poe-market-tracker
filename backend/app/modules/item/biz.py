"""物品库模块业务编排层。

负责事务边界与分层调用（Controller→Biz→Service）。
"""
from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.log import get_logger
from app.modules.item.dto import ItemCreateReq, ItemListReq, ItemTypeStatsRsp, ItemUpdateReq
from app.modules.item.service import ItemService

logger = get_logger(__name__)


class ItemBiz:
    """物品库业务编排。"""

    def __init__(self, session: Session):
        self.session = session
        self.service = ItemService()

    def list(self, req: ItemListReq):
        return self.service.list_items(self.session, req)

    def get_type_stats(self) -> list[ItemTypeStatsRsp]:
        return self.service.get_type_stats(self.session)

    def get(self, item_uuid: str):
        return self.service.get_item(self.session, item_uuid)

    def list_type_options(self):
        return self.service.list_type_options()

    def list_type_groups(self):
        return self.service.list_type_groups()

    def create(self, req: ItemCreateReq):
        rsp = self.service.create_item(self.session, req)
        self.session.commit()
        logger.info("新增物品: %s", req.name_en)
        return rsp

    def update(self, item_uuid: str, req: ItemUpdateReq):
        rsp = self.service.update_item(self.session, item_uuid, req)
        self.session.commit()
        logger.info("更新物品: %s", item_uuid)
        return rsp

    def delete(self, item_uuid: str) -> bool:
        ok = self.service.delete_item(self.session, item_uuid)
        self.session.commit()
        logger.info("删除物品: %s", item_uuid)
        return ok
