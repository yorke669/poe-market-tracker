"""物品掉率来源模块业务编排层。"""
from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.log import get_logger
from app.modules.itemdrop.dto import ItemDropCreateReq, ItemDropUpdateReq
from app.modules.itemdrop.service import ItemDropService

logger = get_logger(__name__)


class ItemDropBiz:
    """物品掉率来源业务编排。"""

    def __init__(self, session: Session):
        self.session = session
        self.service = ItemDropService()

    def list(self, item_uuid: str | None = None, boss_uuid: str | None = None):
        return self.service.list_drops(self.session, item_uuid, boss_uuid)

    def create(self, req: ItemDropCreateReq):
        rsp = self.service.create_drop(self.session, req)
        self.session.commit()
        logger.info("新增掉落记录: item=%s boss=%s", req.item_uuid, req.boss_uuid)
        return rsp

    def update(self, drop_id: int, req: ItemDropUpdateReq):
        rsp = self.service.update_drop(self.session, drop_id, req)
        self.session.commit()
        logger.info("更新掉落记录: %s", drop_id)
        return rsp

    def delete(self, drop_id: int) -> bool:
        ok = self.service.delete_drop(self.session, drop_id)
        self.session.commit()
        logger.info("删除掉落记录: %s", drop_id)
        return ok
