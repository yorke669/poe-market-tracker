"""策略模块请求/响应模型（Pydantic）。"""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class StrategyItemDTO(BaseModel):
    """策略物品 DTO（从物品库选择，用 item_uuid 关联）。"""

    item_uuid: str = Field(description="关联 items.item_uuid（从物品库选择）")
    quantity: float = 0
    quantity_is_percent: bool = False
    is_input: bool = False


class StrategyUpsertReq(BaseModel):
    """策略创建/更新请求。"""

    name: str = Field(..., min_length=1, max_length=100, description="策略名称（业务主键）")
    category: str = Field(..., min_length=1, max_length=50)
    description: str | None = None
    author: str | None = None
    wiki_url: str | None = None
    items: list[StrategyItemDTO] = Field(default_factory=list)


class StrategyItemRsp(BaseModel):
    """策略物品响应。"""

    item_uuid: str | None = None
    item_name: str
    query_name_en: str
    query_name_cn: str | None = None
    icon_url: str | None = None
    item_type_en: str | None = None
    item_type_cn: str | None = None
    quantity: float
    quantity_is_percent: bool
    is_input: bool
    last_sync_time: datetime | None = Field(default=None, description="最近同步时间（当前国际服）")


class StrategyRsp(BaseModel):
    """策略响应。"""

    strategy_uuid: str
    name: str
    category: str
    description: str | None = None
    author: str | None = None
    wiki_url: str | None = None
    created_at: datetime
    updated_at: datetime
    items: list[StrategyItemRsp] = Field(default_factory=list)
