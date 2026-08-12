"""价格模块数据访问层（DAO）。

对应 price_history / divine_rates 表，仅做数据访问。
"""
from __future__ import annotations

from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.models import DivineRate, PriceHistory


class PriceHistoryDao:
    """价格历史表 DAO。"""

    @staticmethod
    def add(session: Session, record: PriceHistory) -> PriceHistory:
        session.add(record)
        return record

    @staticmethod
    def get_latest(
        session: Session, item_name_en: str, server: str, league: str
    ) -> PriceHistory | None:
        return session.scalar(
            select(PriceHistory)
            .where(
                PriceHistory.item_name_en == item_name_en,
                PriceHistory.server == server,
                PriceHistory.league == league,
            )
            .order_by(PriceHistory.recorded_at.desc())
            .limit(1)
        )

    @staticmethod
    def list_history(
        session: Session, item_name_en: str, server: str, league: str, days: int = 7
    ) -> list[PriceHistory]:
        # 取最近 days 天（含当天）起始时间之后的所有记录
        start = datetime.now() - timedelta(days=days)
        return list(
            session.scalars(
                select(PriceHistory)
                .where(
                    PriceHistory.item_name_en == item_name_en,
                    PriceHistory.server == server,
                    PriceHistory.league == league,
                    PriceHistory.recorded_at >= start,
                )
                .order_by(PriceHistory.recorded_at.asc())
            )
        )


class DivineRateDao:
    """汇率表 DAO。"""

    @staticmethod
    def add(session: Session, rate: DivineRate) -> DivineRate:
        session.add(rate)
        return rate

    @staticmethod
    def get_latest(session: Session, server: str, league: str) -> DivineRate | None:
        return session.scalar(
            select(DivineRate)
            .where(
                DivineRate.server == server,
                DivineRate.league == league,
            )
            .order_by(DivineRate.recorded_at.desc())
            .limit(1)
        )
