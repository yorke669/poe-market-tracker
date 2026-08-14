"""价格模块请求/响应模型（Pydantic）。"""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class PricePoint(BaseModel):
    """价格历史单点。"""

    price_chaos: float
    price_divine: float
    chaos_per_divine: float
    recorded_at: datetime


class PriceRsp(BaseModel):
    """当前价格响应。"""

    item_name_en: str
    item_name_cn: str | None = None
    server: str
    league: str
    price_chaos: float
    price_divine: float
    chaos_per_divine: float
    recorded_at: datetime


class PriceHistoryRsp(BaseModel):
    """价格历史响应。"""

    item_name_en: str
    server: str
    league: str
    points: list[PricePoint] = Field(default_factory=list)


class PriceHistoryItemRsp(BaseModel):
    """批量历史中的单个物品。"""

    item_uuid: str | None = None
    item_name_en: str = ""
    points: list[PricePoint] = Field(default_factory=list)


class PriceHistoryBatchReq(BaseModel):
    """批量价格历史请求（按 item_uuid）。"""

    item_uuids: list[str] = Field(default_factory=list, description="物品 item_uuid 列表")
    server: str = Field(default="en", description="en=国际服 / cn=国服")
    days: int = Field(default=7, ge=1, le=90, description="历史天数")


class PriceHistoryBatchRsp(BaseModel):
    """批量价格历史响应。"""

    server: str
    league: str
    days: int
    items: list[PriceHistoryItemRsp] = Field(default_factory=list)


class PriceRefreshReq(BaseModel):
    """手动刷新价格请求。"""

    strategy_uuid: str | None = Field(default=None, description="指定策略 strategy_uuid，为空则刷新全部策略物品")
    server: str = Field(default="en", description="en=国际服 / cn=国服（cn 预留）")


class PriceCheckItemReq(BaseModel):
    """名称校验请求中的单个物品。"""

    item_name_en: str = Field(description="要校验的 poe.ninja 英文名（query_name_en）")
    item_name_cn: str | None = Field(default=None, description="中文名，仅展示用")
    item_type_en: str | None = Field(default=None, description="物品类型英文（如 SkillGem/Fragment），标注后只查对应 type 接口")
    item_uuid: str | None = Field(default=None, description="关联 items.item_uuid，检测后记录状态到物品")


class PriceCheckReq(BaseModel):
    """名称校验请求：实时查询 poe.ninja 是否能获取到价格（不入库）。"""

    items: list[PriceCheckItemReq] = Field(default_factory=list, description="待校验的物品列表")
    server: str = Field(default="en", description="en=国际服 / cn=国服（cn 预留）")


class PriceCheckItemRsp(BaseModel):
    """单个物品的校验结果。"""

    item_name_en: str
    item_name_cn: str | None = None
    found: bool = Field(description="是否在 poe.ninja 查到价格")
    chaos: float | None = Field(default=None, description="查到时的混沌价")
    divine: float | None = Field(default=None, description="查到时的神圣价")


class PriceCheckRsp(BaseModel):
    """名称校验结果。"""

    server: str
    league: str
    total: int
    found: int
    not_found: int
    items: list[PriceCheckItemRsp] = Field(default_factory=list)


class PriceRefreshRsp(BaseModel):
    """价格刷新结果。"""

    server: str
    league: str
    chaos_per_divine: float
    total_items: int
    succeeded: int
    failed: int
    details: list[dict] = Field(default_factory=list)


class PriceSyncReq(BaseModel):
    """价格同步请求（走限流）。"""

    strategy_uuid: str | None = Field(default=None, description="指定策略，为空则同步全部 items")
    server: str = Field(default="en", description="en=国际服 / cn=国服（cn 预留）")


class PriceSyncRsp(BaseModel):
    """价格同步结果。"""

    server: str
    league: str
    chaos_per_divine: float
    total: int
    succeeded: int
    skipped: int
    failed: int
    details: list[dict] = Field(default_factory=list)
