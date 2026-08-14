"""同步管理模块请求/响应模型（Pydantic）。"""
from __future__ import annotations

from pydantic import BaseModel, Field


class SyncSettingsRsp(BaseModel):
    """后台同步配置响应。"""

    enabled: bool = Field(description="是否开启后台定时同步")
    interval_seconds: int = Field(description="同步周期（秒）")


class SyncSettingsUpdateReq(BaseModel):
    """更新后台同步配置请求。"""

    enabled: bool | None = Field(default=None, description="是否开启后台定时同步")
    interval_seconds: int | None = Field(default=None, ge=10, le=86400, description="同步周期（秒），最小 10 秒")
