"""Boss 库模块 DTO。"""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class BossCreateReq(BaseModel):
    """新增 Boss 请求。"""

    name: str = Field(description="Boss 名称（含具体难度，如 贤主 84 / 贤主 85）")
    name_en: str | None = Field(default=None, description="Boss 英文名")
    zone: str | None = Field(default=None, description="所在区域/地图")
    description: str | None = Field(default=None, description="描述/机制")
    icon_url: str | None = Field(default=None, description="图标 URL")
    source_url: str | None = Field(default=None, description="掉落表来源链接")


class BossUpdateReq(BaseModel):
    """更新 Boss 请求（所有字段可选，仅更新传入的非空字段）。"""

    name: str | None = Field(default=None, description="Boss 名称")
    name_en: str | None = Field(default=None, description="Boss 英文名")
    zone: str | None = Field(default=None, description="所在区域/地图")
    description: str | None = Field(default=None, description="描述/机制")
    icon_url: str | None = Field(default=None, description="图标 URL")
    source_url: str | None = Field(default=None, description="掉落表来源链接")


class BossRsp(BaseModel):
    """Boss 响应。"""

    boss_uuid: str
    name: str
    name_en: str | None = None
    zone: str | None = None
    description: str | None = None
    icon_url: str | None = None
    source_url: str | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None
