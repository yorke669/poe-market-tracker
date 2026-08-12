"""策略模块服务层（核心业务逻辑）。

负责 YAML 解析、策略 upsert 判断与组装、以及对外查询逻辑。
不直接操作 HTTP 请求对象。
"""
from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

import yaml
from sqlalchemy.orm import Session

from app.core.config import BASE_DIR
from app.core.exception import BusinessException
from app.core.models import Strategy, StrategyItem
from app.core.log import get_logger
from app.modules.strategy.dao import StrategyDao, StrategyItemDao
from app.modules.strategy.dto import StrategyItemRsp, StrategyRsp

logger = get_logger(__name__)

STRATEGIES_DIR = BASE_DIR / "config" / "strategies"


class StrategyService:
    """策略核心服务。"""

    # ---------- YAML 解析 ----------

    @staticmethod
    def scan_yaml_files() -> List[Path]:
        """扫描 config/strategies/ 下所有 .yaml 文件。"""
        if not STRATEGIES_DIR.exists():
            return []
        return sorted(STRATEGIES_DIR.glob("*.yaml"))

    @staticmethod
    def parse_yaml(file_path: Path) -> Dict[str, Any]:
        """解析单个 YAML 策略文件。"""
        with open(file_path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
        if not data.get("name"):
            raise BusinessException(msg=f"策略文件缺少 name: {file_path.name}")
        return data

    @staticmethod
    def yaml_to_upsert_req(data: Dict[str, Any]) -> "StrategyUpsertReq":
        """将 YAML dict 转换为 upsert 请求模型。"""
        from app.modules.strategy.dto import StrategyItemDTO, StrategyUpsertReq

        items = []
        for item in data.get("items", []) or []:
            items.append(
                StrategyItemDTO(
                    item_name=item.get("item_name", ""),
                    query_name_en=item.get("query_name_en", ""),
                    query_name_cn=item.get("query_name_cn"),
                    icon_url=item.get("icon_url"),
                    quantity=float(item.get("quantity", 0)),
                    quantity_is_percent=bool(item.get("quantity_is_percent", False)),
                    is_input=bool(item.get("is_input", False)),
                )
            )
        return StrategyUpsertReq(
            name=data["name"],
            category=data.get("category", "未分类"),
            description=data.get("description"),
            author=data.get("author"),
            wiki_url=data.get("wiki_url"),
            items=items,
        )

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
            StrategyDao.add(session, strategy)
        else:
            # 全量替换物品：删除旧物品
            StrategyItemDao.delete_by_strategy(session, strategy.id)

        for item_req in req.items:
            item = StrategyItem(
                strategy_id=strategy.id,
                item_name=item_req.item_name,
                query_name_en=item_req.query_name_en,
                query_name_cn=item_req.query_name_cn,
                icon_url=item_req.icon_url,
                quantity=item_req.quantity,
                quantity_is_percent=item_req.quantity_is_percent,
                is_input=item_req.is_input,
            )
            StrategyItemDao.add(session, item)
        return strategy

    # ---------- 查询 ----------

    @staticmethod
    def _to_rsp(session: Session, strategy: Strategy) -> StrategyRsp:
        items = StrategyItemDao.list_by_strategy(session, strategy.id)
        return StrategyRsp(
            id=strategy.id,
            name=strategy.name,
            category=strategy.category,
            description=strategy.description,
            author=strategy.author,
            wiki_url=strategy.wiki_url,
            created_at=strategy.created_at,
            updated_at=strategy.updated_at,
            items=[StrategyItemRsp.model_validate(i.__dict__) for i in items],
        )

    def list_strategies(self, session: Session) -> List[StrategyRsp]:
        return [self._to_rsp(session, s) for s in StrategyDao.list_all(session)]

    def get_strategy(self, session: Session, name: str) -> StrategyRsp:
        strategy = StrategyDao.get_by_name(session, name)
        if strategy is None:
            raise BusinessException(code=404, msg=f"策略不存在: {name}")
        return self._to_rsp(session, strategy)

    def delete_strategy(self, session: Session, name: str) -> bool:
        strategy = StrategyDao.get_by_name(session, name)
        if strategy is None:
            raise BusinessException(code=404, msg=f"策略不存在: {name}")
        session.delete(strategy)
        return True

    def list_item_names_for_price(
        self, session: Session, strategy_name: str | None = None
    ) -> List[Dict[str, Any]]:
        """收集待抓取物品名（按 query_name_en 去重），供价格模块复用。

        不直接操作 dao，由本 service 封装策略物品的数据访问。
        """
        if strategy_name:
            strategy = StrategyDao.get_by_name(session, strategy_name)
            if strategy is None:
                raise BusinessException(code=404, msg=f"策略不存在: {strategy_name}")
            strategies = [strategy]
        else:
            strategies = StrategyDao.list_all(session)

        seen: Dict[str, Dict[str, Any]] = {}
        for strategy in strategies:
            for item in StrategyItemDao.list_by_strategy(session, strategy.id):
                qen = item.query_name_en
                if qen and qen not in seen:
                    seen[qen] = {
                        "query_name_en": qen,
                        "query_name_cn": item.query_name_cn,
                    }
        return list(seen.values())
