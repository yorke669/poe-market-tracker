"""策略模块数据访问层（DAO）。

对应 strategies / strategy_items 表，仅做数据访问，不含业务判断。
"""
from __future__ import annotations

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.core.models import Strategy, StrategyItem


class StrategyDao:
    """策略表 DAO。"""

    @staticmethod
    def get_by_name(session: Session, name: str) -> Strategy | None:
        return session.scalar(select(Strategy).where(Strategy.name == name))

    @staticmethod
    def list_all(session: Session) -> list[Strategy]:
        return list(session.scalars(select(Strategy).order_by(Strategy.id)))

    @staticmethod
    def get_by_uuid(session: Session, strategy_uuid: str) -> Strategy | None:
        return session.scalar(select(Strategy).where(Strategy.strategy_uuid == strategy_uuid))

    @staticmethod
    def add(session: Session, strategy: Strategy) -> Strategy:
        session.add(strategy)
        session.flush()  # 获取 id
        return strategy


class StrategyItemDao:
    """策略物品表 DAO。"""

    @staticmethod
    def list_by_strategy(session: Session, strategy_uuid: str) -> list[StrategyItem]:
        return list(
            session.scalars(
                select(StrategyItem).where(StrategyItem.strategy_uuid == strategy_uuid)
            )
        )

    @staticmethod
    def delete_by_strategy(session: Session, strategy_uuid: str) -> None:
        session.execute(
            delete(StrategyItem).where(StrategyItem.strategy_uuid == strategy_uuid)
        )

    @staticmethod
    def add(session: Session, item: StrategyItem) -> StrategyItem:
        session.add(item)
        return item
