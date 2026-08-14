"""策略模块业务编排层（Biz）。

负责 CRUD 编排与事务边界。仅调用 service 层。
策略数据全部由数据库管理，不从 YAML 加载。
"""
from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.database import transaction
from app.core.log import get_logger
from app.modules.strategy.dto import StrategyRsp, StrategyUpsertReq
from app.modules.strategy.service import StrategyService

logger = get_logger(__name__)


class StrategyBiz:
    def __init__(self, session: Session):
        self.session = session
        self.service = StrategyService()

    def list_strategies(self, server: str = "en") -> list[StrategyRsp]:
        return self.service.list_strategies(self.session, server)

    def get_strategy(self, strategy_uuid: str, server: str = "en") -> StrategyRsp:
        return self.service.get_strategy(self.session, strategy_uuid, server)

    def upsert_strategy(self, req: StrategyUpsertReq, server: str = "en") -> StrategyRsp:
        with transaction(self.session) as s:
            strategy = self.service.upsert(s, req)
            uuid = strategy.strategy_uuid
        return self.service.get_strategy(self.session, uuid, server)

    def delete_strategy(self, strategy_uuid: str) -> None:
        with transaction(self.session) as s:
            self.service.delete_strategy(s, strategy_uuid)
