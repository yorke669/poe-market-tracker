"""Boss 库模块数据访问层（DAO）。

对应 bosses 表，仅做数据访问，不含业务判断。
"""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.models import Boss


class BossDao:
    """Boss 库表 DAO。"""

    @staticmethod
    def list_all(session: Session) -> list[Boss]:
        return list(session.scalars(select(Boss).order_by(Boss.id)))

    @staticmethod
    def get_by_id(session: Session, boss_id: int) -> Boss | None:
        return session.get(Boss, boss_id)

    @staticmethod
    def get_by_uuid(session: Session, boss_uuid: str) -> Boss | None:
        return session.scalar(select(Boss).where(Boss.boss_uuid == boss_uuid))

    @staticmethod
    def get_by_name(session: Session, name: str) -> Boss | None:
        return session.scalar(select(Boss).where(Boss.name == name))

    @staticmethod
    def add(session: Session, boss: Boss) -> Boss:
        session.add(boss)
        session.flush()  # 获取 boss_uuid
        return boss
