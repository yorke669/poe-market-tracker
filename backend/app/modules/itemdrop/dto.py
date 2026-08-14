"""物品掉率来源模块 DTO。"""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class ItemDropCreateReq(BaseModel):
    """新增掉落记录请求。"""

    item_uuid: str = Field(description="关联 items.item_uuid")
    drop_source: str = Field(default="boss", description="boss/world/map/craft")
    boss_uuid: str | None = Field(default=None, description="关联 bosses.boss_uuid，drop_source=boss 时填")
    drop_rate: float | None = Field(default=None, description="掉率百分比，空=未知")
    drop_rate_confidence: str | None = Field(default=None, description="exact/estimate/unknown")
    drop_item_level: int | None = Field(default=None, description="掉落物基底等级 iLvl（可选）")
    note: str | None = Field(default=None, description="备注")


class ItemDropUpdateReq(BaseModel):
    """更新掉落记录请求（所有字段可选）。"""

    item_uuid: str | None = Field(default=None)
    drop_source: str | None = Field(default=None)
    boss_uuid: str | None = Field(default=None)
    drop_rate: float | None = Field(default=None)
    drop_rate_confidence: str | None = Field(default=None)
    drop_item_level: int | None = Field(default=None)
    note: str | None = Field(default=None)


class ItemDropRsp(BaseModel):
    """掉落记录响应。"""

    id: int
    item_uuid: str
    drop_source: str
    boss_uuid: str | None = None
    drop_rate: float | None = None
    drop_rate_confidence: str | None = None
    drop_item_level: int | None = None
    note: str | None = None
    updated_at: datetime | None = None
