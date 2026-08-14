"""价格模块业务编排层（Biz）。

负责抓取调度、刷新流程编排与事务边界。仅调用 service 层与 scraper。
"""
from __future__ import annotations

from typing import Dict, List

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import transaction
from app.core.log import get_logger
from app.modules.price.dto import (
    PriceCheckReq, PriceCheckRsp, PriceHistoryRsp, PriceHistoryBatchReq,
    PriceHistoryBatchRsp, PriceRefreshRsp, PriceRsp, PriceSyncRsp,
)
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

    def get_current_price_by_uuid(self, item_uuid: str, server: str) -> PriceRsp:
        return self.service.get_current_price_by_uuid(self.session, item_uuid, server)

    def check(self, req: PriceCheckReq) -> PriceCheckRsp:
        """校验一组物品名称能否实时从 poe.ninja 查到价格（不入库）。

        用于管理界面逐个 check query_name_en，未命中提示用户修正名称。
        检测结果会记录到对应 item 的检测状态字段。
        """
        from datetime import datetime

        from app.modules.item.dao import ItemDao

        self.service.validate_server(req.server)
        scraper = PoeNinjaScraper()
        rsp = self.service.check_items(scraper, req.items)

        # 记录检测状态到物品（pass/fail + 检测时间）
        if req.server in ("en", "cn"):
            status_field = "check_status_en" if req.server == "en" else "check_status_cn"
            time_field = "check_time_en" if req.server == "en" else "check_time_cn"
            now = datetime.now()
            with transaction(self.session) as s:
                for item_req, item_rsp in zip(req.items, rsp.items):
                    if not item_req.item_uuid:
                        continue
                    item = ItemDao.get_by_uuid(s, item_req.item_uuid)
                    if item is None:
                        continue
                    setattr(item, status_field, "pass" if item_rsp.found else "fail")
                    setattr(item, time_field, now)

        logger.info("名称校验完成: total=%s found=%s not_found=%s", rsp.total, rsp.found, rsp.not_found)
        return rsp

    def get_history(self, item_name: str, server: str, days: int = 7) -> PriceHistoryRsp:
        return self.service.get_history(self.session, item_name, server, days)

    def get_history_batch(self, req: PriceHistoryBatchReq) -> PriceHistoryBatchRsp:
        return self.service.get_history_batch(self.session, req.item_uuids, req.server, req.days)

    def refresh(self, strategy_uuid: str | None, server: str) -> PriceRefreshRsp:
        """手动刷新价格。

        拉取指定策略（或全部策略）的物品，从 poe.ninja 抓取并入库。
        """
        from datetime import datetime

        from app.modules.item.dao import ItemDao

        self.service.validate_server(server)
        league = settings.scraper.default_league

        scraper = PoeNinjaScraper()
        chaos_per_divine = self.service.fetch_chaos_per_divine(scraper, league)

        # 收集待抓取物品（经 strategy service 封装，去重）
        items = self.strategy_service.list_item_names_for_price(self.session, strategy_uuid)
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
                    price = scraper.get_price(qen, qcn, item.get("item_type"))
                    if price is None:
                        failed += 1
                        details.append({"item_name_en": qen, "status": "not_found"})
                        logger.warning("价格未找到: %s", qen)
                        continue
                    self.service.save_price(
                        s, qen, qcn, server, league,
                        chaos=price.get("chaos"), divine=price.get("divine"),
                        chaos_per_divine=chaos_per_divine,
                        item_uuid=item.get("item_uuid"),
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

    def sync(self, req: PriceSyncReq) -> PriceSyncRsp:
        """同步价格（走限流）：指定策略或全部 items，逐物品抓价入库。"""
        with transaction(self.session) as s:
            data = self.service.sync_items(s, server=req.server, strategy_uuid=req.strategy_uuid)
        logger.info(
            "价格同步完成: server=%s total=%s succeeded=%s skipped=%s failed=%s",
            req.server, data["total"], data["succeeded"], data["skipped"], data["failed"],
        )
        return PriceSyncRsp(**data)
