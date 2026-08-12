"""策略模块业务编排层（Biz）。

负责 YAML 同步调度、CRUD 编排与事务边界。仅调用 service 层。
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

    def sync_from_yaml(self) -> int:
        """扫描 YAML 文件并同步到数据库，返回同步的策略数量。"""
        service = self.service
        files = service.scan_yaml_files()
        count = 0
        with transaction(self.session) as s:
            for path in files:
                data = service.parse_yaml(path)
                req = service.yaml_to_upsert_req(data)
                service.upsert(s, req)
                count += 1
                logger.info("YAML 同步策略: %s (%s)", req.name, path.name)
        logger.info("YAML 同步完成，共 %s 个策略", count)
        return count

    def list_strategies(self) -> list[StrategyRsp]:
        return self.service.list_strategies(self.session)

    def get_strategy(self, name: str) -> StrategyRsp:
        return self.service.get_strategy(self.session, name)

    def upsert_strategy(self, req: StrategyUpsertReq) -> StrategyRsp:
        with transaction(self.session) as s:
            self.service.upsert(s, req)
        return self.service.get_strategy(self.session, req.name)

    def delete_strategy(self, name: str) -> None:
        with transaction(self.session) as s:
            self.service.delete_strategy(s, name)
