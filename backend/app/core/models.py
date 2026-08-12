"""数据库模型定义。

SQLAlchemy Declarative Base 与全部业务表。严格对应 design.md 第 4 节数据模型。
"""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Declarative Base 基类。"""


class Strategy(Base):
    """策略表（design.md 4.1）。"""

    __tablename__ = "strategies"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    category: Mapped[str] = mapped_column(String(50), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    author: Mapped[str | None] = mapped_column(String(50), nullable=True)
    wiki_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.now
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.now, onupdate=datetime.now
    )


class StrategyItem(Base):
    """策略物品表（design.md 4.2）。"""

    __tablename__ = "strategy_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    strategy_id: Mapped[int] = mapped_column(
        ForeignKey("strategies.id", ondelete="CASCADE"), nullable=False
    )
    item_name: Mapped[str] = mapped_column(String(200), nullable=False)
    query_name_en: Mapped[str] = mapped_column(String(200), nullable=False)
    query_name_cn: Mapped[str | None] = mapped_column(String(200), nullable=True)
    icon_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    quantity: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    quantity_is_percent: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    is_input: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.now
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.now, onupdate=datetime.now
    )


class PriceHistory(Base):
    """价格历史表（design.md 4.3）。"""

    __tablename__ = "price_history"
    __table_args__ = (
        Index("idx_price_item_server_league_time", "item_name_en", "server", "league", "recorded_at"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    item_name_en: Mapped[str] = mapped_column(String(200), nullable=False)
    item_name_cn: Mapped[str | None] = mapped_column(String(200), nullable=True)
    server: Mapped[str] = mapped_column(String(20), nullable=False, default="en")
    league: Mapped[str] = mapped_column(String(50), nullable=False)
    price_chaos: Mapped[float] = mapped_column(Float, nullable=False)
    price_divine: Mapped[float] = mapped_column(Float, nullable=False)
    chaos_per_divine: Mapped[float] = mapped_column(Float, nullable=False)
    recorded_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.now
    )


class ItemAlias(Base):
    """物品名称映射表（design.md 4.6）。"""

    __tablename__ = "item_aliases"
    __table_args__ = (
        Index("idx_alias_name_server", "item_name_en", "server"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    item_name_en: Mapped[str] = mapped_column(String(200), nullable=False)
    alias: Mapped[str] = mapped_column(String(200), nullable=False)
    server: Mapped[str | None] = mapped_column(String(20), nullable=True)


class DivineRate(Base):
    """汇率表（design.md 4.7）。"""

    __tablename__ = "divine_rates"
    __table_args__ = (
        Index("idx_rate_server_league_time", "server", "league", "recorded_at"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    server: Mapped[str] = mapped_column(String(20), nullable=False, default="en")
    league: Mapped[str] = mapped_column(String(50), nullable=False)
    chaos_per_divine: Mapped[float] = mapped_column(Float, nullable=False)
    recorded_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.now
    )
