"""同步管理模块路由层（Controller）。

路由入口，参数校验，调用 biz，返回统一响应。不写业务逻辑。
"""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.response import ok
from app.modules.sync.biz import SyncBiz
from app.modules.sync.dto import SyncSettingsUpdateReq

router = APIRouter()


@router.get("/sync-settings")
def get_sync_settings(db: Session = Depends(get_db)):
    """读取后台价格同步配置（开关 + 周期）。"""
    data = SyncBiz(db).get_settings()
    return ok(data)


@router.put("/sync-settings")
def update_sync_settings(req: SyncSettingsUpdateReq, db: Session = Depends(get_db)):
    """更新后台价格同步配置并即时生效。"""
    data = SyncBiz(db).update_settings(req)
    return ok(data, msg="同步配置已更新")
