"""Boss 库模块业务编排层。

负责事务边界与分层调用（Controller→Biz→Service）。
"""
from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.log import get_logger
from app.modules.boss.dto import BossCreateReq, BossUpdateReq
from app.modules.boss.service import BossService

logger = get_logger(__name__)


class BossBiz:
    """Boss 库业务编排。"""

    def __init__(self, session: Session):
        self.session = session
        self.service = BossService()

    def list(self):
        return self.service.list_bosses(self.session)

    def get(self, boss_uuid: str):
        return self.service.get_boss(self.session, boss_uuid)

    def create(self, req: BossCreateReq):
        rsp = self.service.create_boss(self.session, req)
        self.session.commit()
        logger.info("新增 Boss: %s", req.name)
        return rsp

    def update(self, boss_uuid: str, req: BossUpdateReq):
        rsp = self.service.update_boss(self.session, boss_uuid, req)
        self.session.commit()
        logger.info("更新 Boss: %s", boss_uuid)
        return rsp

    def delete(self, boss_uuid: str) -> bool:
        ok = self.service.delete_boss(self.session, boss_uuid)
        self.session.commit()
        logger.info("删除 Boss: %s", boss_uuid)
        return ok
