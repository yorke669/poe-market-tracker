"""价格模块服务层（核心业务逻辑）。

负责汇率换算（design.md 4.3）、当前价/历史查询、刷新流程编排的数据操作。
"""
from __future__ import annotations

from datetime import datetime
from typing import Dict, List, Optional, Tuple

from sqlalchemy.orm import Session

from app.core.exception import BusinessException
from app.core.log import get_logger
from app.core.models import DivineRate, PriceHistory
from app.modules.price.dao import DivineRateDao, PriceHistoryDao
from app.modules.price.dto import (
    PriceCheckItemRsp, PriceCheckItemReq, PriceCheckRsp, PriceHistoryRsp,
    PriceHistoryItemRsp, PriceHistoryBatchRsp, PricePoint, PriceRsp,
)

logger = get_logger(__name__)

SUPPORTED_SERVERS = {"en", "cn"}


def convert_to_dual(
    chaos: float | None, divine: float | None, chaos_per_divine: float
) -> Tuple[float, float]:
    """按 design.md 4.3 换算为双字段（price_chaos, price_divine），两值始终有值。

    - 若提供了 divine 原价，则 price_divine=原值，price_chaos=原值×汇率
    - 若提供了 chaos 原价，则 price_chaos=原值，price_divine=原值÷汇率
    优先使用 divine 口径（poe.ninja 物品两条都返回，divine 更稳定）。
    """
    if chaos_per_divine <= 0:
        raise BusinessException(code=1, msg="汇率无效，无法换算")

    if divine is not None and divine > 0:
        price_divine = round(float(divine), 4)
        price_chaos = round(float(divine) * chaos_per_divine, 4)
    elif chaos is not None and chaos > 0:
        price_chaos = round(float(chaos), 4)
        price_divine = round(float(chaos) / chaos_per_divine, 4)
    else:
        raise BusinessException(code=1, msg="物品价格无效")
    return price_chaos, price_divine


class PriceService:
    """价格核心服务。"""

    @staticmethod
    def validate_server(server: str) -> str:
        """校验服务器参数，仅支持 en（cn 预留）。"""
        if server not in SUPPORTED_SERVERS:
            raise BusinessException(code=1, msg=f"不支持的服务器: {server}")
        if server == "cn":
            raise BusinessException(code=1, msg="国服(cn)价格抓取暂未实现")
        return server

    @staticmethod
    def save_price(
        session: Session,
        item_name_en: str,
        item_name_cn: str | None,
        server: str,
        league: str,
        chaos: float,
        divine: float,
        chaos_per_divine: float,
        item_uuid: str | None = None,
    ) -> PriceHistory:
        """保存一条价格记录（含汇率快照），并更新 Item 表最新价格。"""
        from app.modules.item.dao import ItemDao

        price_chaos, price_divine = convert_to_dual(chaos, divine, chaos_per_divine)
        record = PriceHistory(
            item_uuid=item_uuid,
            item_name_en=item_name_en,
            item_name_cn=item_name_cn,
            server=server,
            league=league,
            price_chaos=price_chaos,
            price_divine=price_divine,
            chaos_per_divine=chaos_per_divine,
            recorded_at=datetime.now(),
        )
        PriceHistoryDao.add(session, record)

        # 更新 Item 表最新价格
        if item_uuid:
            item = ItemDao.get_by_uuid(session, item_uuid)
            if item:
                now = datetime.now()
                if server == "en":
                    item.price_chaos_en = price_chaos
                    item.price_divine_en = price_divine
                    item.last_sync_time_en = now
                    logger.info(f"更新物品价格: {item_name_en} -> chaos={price_chaos}, divine={price_divine}")
                elif server == "cn":
                    item.price_chaos_cn = price_chaos
                    item.price_divine_cn = price_divine
                    item.last_sync_time_cn = now
            else:
                logger.warning(f"物品不存在: item_uuid={item_uuid}")
        else:
            logger.warning(f"item_uuid 为空，跳过更新: {item_name_en}")

        return record

    @staticmethod
    def save_divine_rate(session: Session, server: str, league: str, chaos_per_divine: float) -> DivineRate:
        """保存当日汇率快照。"""
        rate = DivineRate(
            server=server, league=league, chaos_per_divine=chaos_per_divine
        )
        DivineRateDao.add(session, rate)
        return rate

    @staticmethod
    def fetch_chaos_per_divine(scraper, league: str) -> float:
        """从抓取器获取当日汇率，并校验有效性。"""
        try:
            rate = float(scraper.get_chaos_per_divine())
        except Exception as exc:  # noqa: BLE001
            logger.error("获取汇率失败: %s", exc)
            raise BusinessException(code=1, msg="获取 Divine Orb 汇率失败") from exc
        if rate <= 0:
            raise BusinessException(code=1, msg="获取 Divine Orb 汇率为空或无效")
        logger.info("当日汇率 1 divine = %s chaos (league=%s)", rate, league)
        return rate

    def get_current_price(
        self, session: Session, item_name: str, server: str, item_uuid: str | None = None
    ) -> PriceRsp:
        """获取物品当前价格。"""
        self.validate_server(server)
        league = self._league()
        record = PriceHistoryDao.get_latest(session, item_name, server, league, item_uuid)
        if record is None:
            raise BusinessException(code=404, msg=f"暂无价格数据: {item_name} (server={server})")
        return PriceRsp(
            item_name_en=record.item_name_en,
            item_name_cn=record.item_name_cn,
            server=record.server,
            league=record.league,
            price_chaos=record.price_chaos,
            price_divine=record.price_divine,
            chaos_per_divine=record.chaos_per_divine,
            recorded_at=record.recorded_at,
        )

    def get_history(
        self, session: Session, item_name: str, server: str, days: int = 7, item_uuid: str | None = None
    ) -> PriceHistoryRsp:
        """获取价格历史（最近 days 天）。"""
        self.validate_server(server)
        league = self._league()
        records = PriceHistoryDao.list_history(session, item_name, server, league, days, item_uuid)
        if not records:
            raise BusinessException(code=404, msg=f"暂无价格历史: {item_name} (server={server})")
        return PriceHistoryRsp(
            item_name_en=item_name,
            server=server,
            league=league,
            points=[
                PricePoint(
                    price_chaos=r.price_chaos,
                    price_divine=r.price_divine,
                    chaos_per_divine=r.chaos_per_divine,
                    recorded_at=r.recorded_at,
                )
                for r in records
            ],
        )

    def get_history_batch(
        self, session: Session, item_uuids: List[str], server: str, days: int
    ) -> PriceHistoryBatchRsp:
        """按 item_uuid 批量获取价格历史（数据库一次查询 + 分组）。"""
        from app.modules.item.dao import ItemDao

        self.validate_server(server)
        league = self._league()

        # 一次性查询全部目标物品在时间范围内的记录，再按 item_uuid 分组
        records = PriceHistoryDao.list_history_batch(session, item_uuids, server, league, days)
        grouped: Dict[str, List[PriceHistory]] = {}
        for r in records:
            grouped.setdefault(r.item_uuid, []).append(r)

        # 组装各物品响应（保持入参顺序）
        result_items: List[PriceHistoryItemRsp] = []
        for uuid in item_uuids:
            item = ItemDao.get_by_uuid(session, uuid)
            name_en = item.name_en if item else ""
            result_items.append(
                PriceHistoryItemRsp(
                    item_uuid=uuid,
                    item_name_en=name_en,
                    points=[
                        PricePoint(
                            price_chaos=r.price_chaos,
                            price_divine=r.price_divine,
                            chaos_per_divine=r.chaos_per_divine,
                            recorded_at=r.recorded_at,
                        )
                        for r in grouped.get(uuid, [])
                    ],
                )
            )
        return PriceHistoryBatchRsp(server=server, league=league, days=days, items=result_items)

    @staticmethod
    def check_items(scraper, items: List[PriceCheckItemReq]) -> PriceCheckRsp:
        """实时校验一组物品名称能否在 poe.ninja 查到价格（不入库）。

        对每个 item 调用 scraper.get_price 实时查询，命中则记录价格，
        未命中则 found=False，由前端提示用户修正 query_name_en。
        """
        from app.core.config import settings

        results: List[PriceCheckItemRsp] = []
        for item in items:
            qen = item.item_name_en.strip() if item.item_name_en else ""
            if not qen:
                results.append(PriceCheckItemRsp(item_name_en=item.item_name_en, item_name_cn=item.item_name_cn, found=False))
                continue
            price = scraper.get_price(qen, item.item_name_cn, item.item_type_en)
            if price is not None:
                results.append(
                    PriceCheckItemRsp(
                        item_name_en=qen,
                        item_name_cn=item.item_name_cn,
                        found=True,
                        chaos=price.get("chaos"),
                        divine=price.get("divine"),
                    )
                )
            else:
                results.append(
                    PriceCheckItemRsp(item_name_en=qen, item_name_cn=item.item_name_cn, found=False)
                )

        league = settings.scraper.default_league
        found = sum(1 for r in results if r.found)
        return PriceCheckRsp(
            server="en",
            league=league,
            total=len(results),
            found=found,
            not_found=len(results) - found,
            items=results,
        )

    @staticmethod
    def _league() -> str:
        from app.core.config import settings

        return settings.scraper.default_league

    @staticmethod
    def sync_items(
        session: Session,
        server: str = "en",
        strategy_uuid: str | None = None,
    ) -> Dict[str, Any]:
        """同步价格：对指定策略或全部 items 逐物品抓价入库（含限流）。

        限流：按 item 对应服的 last_sync_time + sync_interval 判断，本周期内已同步则跳过。
        同步成功：写一条 price_history，并更新 item.last_sync_time_{server}。
        """
        from datetime import datetime, timedelta

        from app.core.config import settings
        from app.modules.item.dao import ItemDao
        from app.modules.sync.dao import AppSettingDao
        from app.modules.sync.service import KEY_INTERVAL
        from app.scrapers.poe_ninja import PoeNinjaScraper

        PriceService.validate_server(server)
        league = settings.scraper.default_league
        interval = AppSettingDao.get_int(session, KEY_INTERVAL, default=3600)

        # 收集待同步物品
        items: list = []
        if strategy_uuid:
            from app.modules.strategy.dao import StrategyItemDao

            si_rows = StrategyItemDao.list_by_strategy(session, strategy_uuid)
            seen = set()
            for si in si_rows:
                if si.item_uuid and si.item_uuid not in seen:
                    seen.add(si.item_uuid)
                    item = ItemDao.get_by_uuid(session, si.item_uuid)
                    if item:
                        items.append(item)
        else:
            items = ItemDao.list_all(session)

        time_field = "last_sync_time_en" if server == "en" else "last_sync_time_cn"
        now = datetime.now()

        scraper = PoeNinjaScraper()
        chaos_per_divine = PriceService.fetch_chaos_per_divine(scraper, league)

        total = len(items)
        succeeded = 0
        skipped = 0
        failed = 0
        details: List[Dict[str, Any]] = []

        for item in items:
            last_sync = getattr(item, time_field)
            if last_sync is not None and (last_sync + timedelta(seconds=interval)) > now:
                skipped += 1
                details.append({"item_name_en": item.name_en, "status": "skipped"})
                continue

            try:
                price = scraper.get_price(item.name_en, item.name_cn, item.item_type_en)
                if price is None:
                    failed += 1
                    details.append({"item_name_en": item.name_en, "status": "not_found"})
                    logger.warning("同步价格未找到: %s", item.name_en)
                    continue
                PriceService.save_price(
                    session, item.name_en, item.name_cn, server, league,
                    chaos=price.get("chaos"), divine=price.get("divine"),
                    chaos_per_divine=chaos_per_divine,
                    item_uuid=item.item_uuid,
                )
                setattr(item, time_field, now)
                succeeded += 1
                details.append({"item_name_en": item.name_en, "status": "ok"})
            except Exception as exc:  # noqa: BLE001
                failed += 1
                details.append({"item_name_en": item.name_en, "status": "error", "msg": str(exc)})
                logger.error("同步价格失败: %s - %s", item.name_en, exc)

        return {
            "server": server,
            "league": league,
            "chaos_per_divine": chaos_per_divine,
            "total": total,
            "succeeded": succeeded,
            "skipped": skipped,
            "failed": failed,
            "details": details,
        }
