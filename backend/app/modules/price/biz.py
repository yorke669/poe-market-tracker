"""价格模块业务编排层（Biz）。

负责抓取调度、刷新流程编排与事务边界。仅调用 service 层与 scraper。
"""
from __future__ import annotations

from typing import Dict, List

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import transaction
from app.core.log import get_logger
from app.modules.price.dto import PriceHistoryRsp, PriceRefreshRsp, PriceRsp
from app.modules.price.service import PriceService
from app.modules.strategy.service import StrategyService
from app.scrapers.poe_ninja import PoeNinjaScraper

logger = get_logger(__name__)


class PriceBiz:
    def __init__(self, session: Session):
        self.session = session
        self.service = PriceService()
        self.strategy_service = StrategyService()

    def get_current_price(self, item_name: str, server: str) -> PriceRsp:
        return self.service.get_current_price(self.session, item_name, server)

    def get_history(self, item_name: str, server: str, days: int = 7) -> PriceHistoryRsp:
        return self.service.get_history(self.session, item_name, server, days)

    def refresh(self, strategy_name: str | None, server: str) -> PriceRefreshRsp:
        """手动刷新价格。

        拉取指定策略（或全部策略）的物品，从 poe.ninja 抓取并入库。
        """
        self.service.validate_server(server)
        league = settings.scraper.default_league

        scraper = PoeNinjaScraper()
        chaos_per_divine = self.service.fetch_chaos_per_divine(scraper, league)

        # 收集待抓取物品（经 strategy service 封装，去重）
        items = self.strategy_service.list_item_names_for_price(self.session, strategy_name)
        logger.info("开始刷新价格: server=%s league=%s 待抓取物品=%s", server, league, len(items))

        total = len(items)
        succeeded = 0
        failed = 0
        details: List[Dict] = []

        with transaction(self.session) as s:
            # 保存当日汇率快照
            self.service.save_divine_rate(s, server, league, chaos_per_divine)

            for item in items:
                qen = item["query_name_en"]
                qcn = item.get("query_name_cn")
                try:
                    price = scraper.get_price(qen, qcn)
                    if price is None:
                        failed += 1
                        details.append({"item_name_en": qen, "status": "not_found"})
                        logger.warning("价格未找到: %s", qen)
                        continue
                    self.service.save_price(
                        s, qen, qcn, server, league,
                        chaos=price.get("chaos"), divine=price.get("divine"),
                        chaos_per_divine=chaos_per_divine,
                    )
                    succeeded += 1
                    details.append({"item_name_en": qen, "status": "ok"})
                except Exception as exc:  # noqa: BLE001
                    failed += 1
                    details.append({"item_name_en": qen, "status": "error", "msg": str(exc)})
                    logger.error("刷新价格失败: %s - %s", qen, exc)

        logger.info("刷新完成: total=%s succeeded=%s failed=%s", total, succeeded, failed)
        return PriceRefreshRsp(
            server=server,
            league=league,
            chaos_per_divine=chaos_per_divine,
            total_items=total,
            succeeded=succeeded,
            failed=failed,
            details=details,
        )
