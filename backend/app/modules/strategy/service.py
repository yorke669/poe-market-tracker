"""策略模块服务层（核心业务逻辑）。

负责策略 CRUD 的组装与对外查询逻辑。策略数据全部由数据库管理，
不再从 YAML 文件加载。不直接操作 HTTP 请求对象。
"""
from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List

from sqlalchemy.orm import Session

from app.core.exception import BusinessException
from app.core.models import Strategy, StrategyItem
from app.modules.strategy.dao import StrategyDao, StrategyItemDao
from app.modules.strategy.dto import StrategyItemRsp, StrategyRsp


class StrategyService:
    """策略核心服务。"""

    # ---------- 组装 / 落库 ----------

    @staticmethod
    def _build_entity(req: "StrategyUpsertReq", existing: Strategy | None) -> Strategy:
        """根据请求构建策略实体（新增或更新）。"""
        if existing is not None:
            existing.category = req.category
            existing.description = req.description
            existing.author = req.author
            existing.wiki_url = req.wiki_url
            existing.updated_at = datetime.now()
            return existing
        return Strategy(
            name=req.name,
            category=req.category,
            description=req.description,
            author=req.author,
            wiki_url=req.wiki_url,
        )

    def upsert(self, session: Session, req: "StrategyUpsertReq") -> Strategy:
        """按 name upsert 策略及其物品（全量替换物品）。"""
        existing = StrategyDao.get_by_name(session, req.name)
        strategy = self._build_entity(req, existing)

        if existing is None:
            StrategyDao.add(session, strategy)  # flush 生成 strategy_uuid
        else:
            # 全量替换物品：删除旧物品
            StrategyItemDao.delete_by_strategy(session, strategy.strategy_uuid)

        for item_req in req.items:
            # 从物品库按 item_uuid 校验存在性，仅存 item_uuid（去冗余）
            from app.modules.item.dao import ItemDao

            item_obj = ItemDao.get_by_uuid(session, item_req.item_uuid)
            if item_obj is None:
                raise BusinessException(code=404, msg=f"物品不存在: {item_req.item_uuid}")
            item = StrategyItem(
                strategy_uuid=strategy.strategy_uuid,
                item_uuid=item_obj.item_uuid,
                quantity=item_req.quantity,
                quantity_is_percent=item_req.quantity_is_percent,
                is_input=item_req.is_input,
            )
            StrategyItemDao.add(session, item)
        return strategy

    # ---------- 查询 ----------

    @staticmethod
    def _to_rsp(session: Session, strategy: Strategy, server: str = "en") -> StrategyRsp:
        """组装策略响应，策略物品展示字段从 items 表 join 获取（单一数据源）。"""
        from app.modules.item.dao import ItemDao

        sync_field = "last_sync_time_en" if server == "en" else "last_sync_time_cn"
        items = StrategyItemDao.list_by_strategy(session, strategy.strategy_uuid)
        item_rsps: list[StrategyItemRsp] = []
        for si in items:
            item_obj = ItemDao.get_by_uuid(session, si.item_uuid) if si.item_uuid else None
            item_rsps.append(
                StrategyItemRsp(
                    item_uuid=si.item_uuid,
                    item_name=(item_obj.name_cn if item_obj else None) or (item_obj.name_en if item_obj else si.item_uuid),
                    query_name_en=item_obj.name_en if item_obj else "",
                    query_name_cn=item_obj.name_cn if item_obj else None,
                    icon_url=item_obj.icon_url if item_obj else None,
                    item_type_en=item_obj.item_type_en if item_obj else None,
                    item_type_cn=item_obj.item_type_cn if item_obj else None,
                    quantity=si.quantity,
                    quantity_is_percent=si.quantity_is_percent,
                    is_input=si.is_input,
                    last_sync_time=getattr(item_obj, sync_field) if item_obj else None,
                )
            )
        return StrategyRsp(
            strategy_uuid=strategy.strategy_uuid,
            name=strategy.name,
            category=strategy.category,
            description=strategy.description,
            author=strategy.author,
            wiki_url=strategy.wiki_url,
            created_at=strategy.created_at,
            updated_at=strategy.updated_at,
            items=item_rsps,
        )

    def list_strategies(self, session: Session, server: str = "en") -> List[StrategyRsp]:
        return [self._to_rsp(session, s, server) for s in StrategyDao.list_all(session)]

    def get_strategy(self, session: Session, strategy_uuid: str, server: str = "en") -> StrategyRsp:
        strategy = StrategyDao.get_by_uuid(session, strategy_uuid)
        if strategy is None:
            raise BusinessException(code=404, msg=f"策略不存在: {strategy_uuid}")
        return self._to_rsp(session, strategy, server)

    def delete_strategy(self, session: Session, strategy_uuid: str) -> bool:
        strategy = StrategyDao.get_by_uuid(session, strategy_uuid)
        if strategy is None:
            raise BusinessException(code=404, msg=f"策略不存在: {strategy_uuid}")
        # strategy_uuid 为纯 String 列，无外键级联，需显式删除关联的策略物品
        StrategyItemDao.delete_by_strategy(session, strategy_uuid)
        session.delete(strategy)
        return True

    def list_item_names_for_price(
        self, session: Session, strategy_uuid: str | None = None
    ) -> List[Dict[str, Any]]:
        """收集待抓取物品名（按 query_name_en 去重），供价格模块复用。

        物品展示字段从 items 表 join 获取（去冗余后的单一数据源）。
        """
        if strategy_uuid:
            strategy = StrategyDao.get_by_uuid(session, strategy_uuid)
            if strategy is None:
                raise BusinessException(code=404, msg=f"策略不存在: {strategy_uuid}")
            strategies = [strategy]
        else:
            strategies = StrategyDao.list_all(session)

        from app.modules.item.dao import ItemDao

        seen: Dict[str, Dict[str, Any]] = {}
        for strategy in strategies:
            for si in StrategyItemDao.list_by_strategy(session, strategy.strategy_uuid):
                if not si.item_uuid:
                    continue
                item_obj = ItemDao.get_by_uuid(session, si.item_uuid)
                if item_obj is None:
                    continue
                qen = item_obj.name_en
                if qen and qen not in seen:
                    seen[qen] = {
                        "query_name_en": qen,
                        "query_name_cn": item_obj.name_cn,
                        "item_type": item_obj.item_type_en,
                        "item_uuid": item_obj.item_uuid,
                    }
        return list(seen.values())
