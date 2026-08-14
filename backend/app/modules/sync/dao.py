"""同步管理模块数据访问层（DAO）。

对应 app_settings 表（同步开关/周期配置），仅做数据访问。
"""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.models import AppSetting


class AppSettingDao:
    """应用配置表 DAO。"""

    @staticmethod
    def get(session: Session, key: str) -> AppSetting | None:
        return session.scalar(select(AppSetting).where(AppSetting.key == key))

    @staticmethod
    def set(session: Session, key: str, value: str) -> AppSetting:
        setting = AppSettingDao.get(session, key)
        if setting is None:
            setting = AppSetting(key=key, value=value)
            session.add(setting)
        else:
            setting.value = value
        return setting

    @staticmethod
    def get_str(session: Session, key: str, default: str) -> str:
        setting = AppSettingDao.get(session, key)
        return setting.value if setting is not None else default

    @staticmethod
    def get_bool(session: Session, key: str, default: bool) -> bool:
        val = AppSettingDao.get_str(session, key, str(default))
        return val.strip().lower() in ("1", "true", "yes", "on")

    @staticmethod
    def get_int(session: Session, key: str, default: int) -> int:
        val = AppSettingDao.get_str(session, key, str(default))
        try:
            return int(float(val))
        except (TypeError, ValueError):
            return default
