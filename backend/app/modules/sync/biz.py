"""同步管理模块业务编排层（Biz）。

仅调用 service 层，负责事务边界与配置应用。
"""
from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.database import transaction
from app.modules.sync.dto import SyncSettingsRsp, SyncSettingsUpdateReq
from app.modules.sync.service import SyncService


class SyncBiz:
    def __init__(self, session: Session):
        self.session = session
        self.service = SyncService()

    def get_settings(self) -> SyncSettingsRsp:
        return self.service.get_settings(self.session)

    def update_settings(self, req: SyncSettingsUpdateReq) -> SyncSettingsRsp:
        with transaction(self.session) as s:
            rsp = self.service.apply_settings(s, req.enabled, req.interval_seconds)
        return rsp
