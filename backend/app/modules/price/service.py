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
from app.modules.price.dto import PriceHistoryRsp, PricePoint, PriceRsp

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
    ) -> PriceHistory:
        """保存一条价格记录（含汇率快照）。"""
        price_chaos, price_divine = convert_to_dual(chaos, divine, chaos_per_divine)
        record = PriceHistory(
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
        self, session: Session, item_name: str, server: str
    ) -> PriceRsp:
        """获取物品当前价格。"""
        self.validate_server(server)
        league = self._league()
        record = PriceHistoryDao.get_latest(session, item_name, server, league)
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

    def get_history(self, session: Session, item_name: str, server: str, days: int = 7) -> PriceHistoryRsp:
        """获取价格历史（最近 days 天）。"""
        self.validate_server(server)
        league = self._league()
        records = PriceHistoryDao.list_history(session, item_name, server, league, days)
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

    @staticmethod
    def _league() -> str:
        from app.core.config import settings

        return settings.scraper.default_league
