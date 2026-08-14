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


def gen_uuid() -> str:
    """生成对外稳定业务标识（UUID 字符串，不含连字符）。"""
    import uuid

    return uuid.uuid4().hex


class Base(DeclarativeBase):
    """Declarative Base 基类。"""


class Strategy(Base):
    """策略表（design.md 4.1）。"""

    __tablename__ = "strategies"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    strategy_uuid: Mapped[str] = mapped_column(String(32), unique=True, nullable=False, default=gen_uuid, comment="对外业务标识，关联 strategy_items.strategy_uuid")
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
    """策略物品表（design.md 4.2）。

    彻底去冗余：仅存 item_uuid 关联 items 表 + 数量/收支属性。
    展示时 join items 获取名称、类型、图标等，单一数据源。
    """

    __tablename__ = "strategy_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    strategy_uuid: Mapped[str] = mapped_column(
        String(32), nullable=False, comment="关联 strategies.strategy_uuid"
    )
    item_uuid: Mapped[str] = mapped_column(String(32), nullable=False, comment="关联 items.item_uuid（从物品库选择）")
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
    item_uuid: Mapped[str | None] = mapped_column(String(32), nullable=True, comment="关联 items.item_uuid，用于按物品查询")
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


class ItemDrop(Base):
    """物品掉率来源表（doc/item_data_model.md 4.3）。

    一个物品可有多条掉落记录（多路径），drop_source=boss 时关联 boss_uuid。
    掉率 drop_rate 为空 = 掉落但掉率未知。
    """

    __tablename__ = "item_drops"
    __table_args__ = (
        Index("idx_drop_item", "item_uuid"),
        Index("idx_drop_boss", "boss_uuid"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    item_uuid: Mapped[str] = mapped_column(String(32), nullable=False, comment="关联 items.item_uuid")
    drop_source: Mapped[str] = mapped_column(String(20), nullable=False, default="boss", comment="boss/world/map/craft")
    boss_uuid: Mapped[str | None] = mapped_column(String(32), nullable=True, comment="关联 bosses.boss_uuid，drop_source=boss 时填")
    drop_rate: Mapped[float | None] = mapped_column(Float, nullable=True, comment="掉率百分比，空=未知")
    drop_rate_confidence: Mapped[str | None] = mapped_column(String(20), nullable=True, default=None, comment="exact/estimate/unknown")
    drop_item_level: Mapped[int | None] = mapped_column(Integer, nullable=True, comment="掉落物基底等级 iLvl（可选）")
    note: Mapped[str | None] = mapped_column(String(200), nullable=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.now, onupdate=datetime.now
    )


class Item(Base):
    """物品库表（doc/item_data_model.md 4.1）。

    物品的静态属性（双语名、类型、变体），对外用 item_uuid 关联。
    """

    __tablename__ = "items"
    __table_args__ = (
        Index("idx_item_name_en", "name_en"),
        Index("idx_item_name_cn", "name_cn"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    item_uuid: Mapped[str] = mapped_column(String(32), unique=True, nullable=False, default=gen_uuid)
    name_en: Mapped[str] = mapped_column(String(200), unique=True, nullable=False)
    name_cn: Mapped[str | None] = mapped_column(String(200), nullable=True)
    item_type_en: Mapped[str | None] = mapped_column(String(50), nullable=True, comment="poe.ninja 物品类型英文，如 SkillGem/Fragment")
    item_type_cn: Mapped[str | None] = mapped_column(String(50), nullable=True, comment="物品类型中文，如 技能宝石/碎片")
    category: Mapped[str | None] = mapped_column(String(20), nullable=True, comment="currency / item，由 item_type_en 推导")
    base_type: Mapped[str | None] = mapped_column(String(200), nullable=True)
    variant: Mapped[str | None] = mapped_column(String(100), nullable=True)
    gem_level: Mapped[int | None] = mapped_column(Integer, nullable=True)
    gem_quality: Mapped[int | None] = mapped_column(Integer, nullable=True)
    corrupted: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    icon_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    details_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    last_sync_time_en: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="国际服(en)最近成功同步时间")
    last_sync_time_cn: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="国服(cn)最近成功同步时间（预留）")
    price_chaos_en: Mapped[float | None] = mapped_column(Float, nullable=True, comment="国际服(en)最新混沌石价格")
    price_divine_en: Mapped[float | None] = mapped_column(Float, nullable=True, comment="国际服(en)最新神圣石价格")
    price_chaos_cn: Mapped[float | None] = mapped_column(Float, nullable=True, comment="国服(cn)最新混沌石价格")
    price_divine_cn: Mapped[float | None] = mapped_column(Float, nullable=True, comment="国服(cn)最新神圣石价格")
    check_status_en: Mapped[str | None] = mapped_column(String(20), nullable=True, comment="国际服(en)检测状态：pass/fail/none")
    check_status_cn: Mapped[str | None] = mapped_column(String(20), nullable=True, comment="国服(cn)检测状态：pass/fail/none")
    check_time_en: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="国际服(en)最近检测时间")
    check_time_cn: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="国服(cn)最近检测时间")
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.now, onupdate=datetime.now
    )


class Boss(Base):
    """Boss 库表（doc/item_data_model.md 4.2）。

    每条记录 = 一个具体难度的 boss（如"贤主 84"/"贤主 85"），对外用 boss_uuid 关联。
    """

    __tablename__ = "bosses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    boss_uuid: Mapped[str] = mapped_column(String(32), unique=True, nullable=False, default=gen_uuid)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    name_en: Mapped[str | None] = mapped_column(String(100), nullable=True)
    zone: Mapped[str | None] = mapped_column(String(100), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    icon_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    source_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.now
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.now, onupdate=datetime.now
    )


class AppSetting(Base):
    """应用配置表（key-value）。

    存放运行时可配置项，如后台价格同步开关与周期。
    页面读写，改后即时生效（不重启进程）。
    """

    __tablename__ = "app_settings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    key: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    value: Mapped[str] = mapped_column(String(500), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.now, onupdate=datetime.now
    )


class ZhEnMapping(Base):
    """中英文对照表。

    存储 PoB 配置文件中的中英文映射关系。
    """

    __tablename__ = "zh_en_mappings"
    __table_args__ = (
        Index("idx_mapping_source_file", "source_file"),
        Index("idx_mapping_key_en", "key_en"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    source_file: Mapped[str] = mapped_column(String(100), nullable=False, comment="来源 CSV 文件名")
    key_en: Mapped[str] = mapped_column(Text, nullable=False, comment="英文键")
    value_cn: Mapped[str] = mapped_column(Text, nullable=False, comment="中文值")
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.now
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.now, onupdate=datetime.now
    )
