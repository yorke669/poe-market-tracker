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


class PriceRefreshReq(BaseModel):
    """手动刷新价格请求。"""

    strategy_name: str | None = Field(default=None, description="指定策略名，为空则刷新全部策略物品")
    server: str = Field(default="en", description="en=国际服 / cn=国服（cn 预留）")


class PriceRefreshRsp(BaseModel):
    """价格刷新结果。"""

    server: str
    league: str
    chaos_per_divine: float
    total_items: int
    succeeded: int
    failed: int
    details: list[dict] = Field(default_factory=list)
