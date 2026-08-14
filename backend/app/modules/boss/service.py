"""Boss 库模块服务层（核心业务逻辑）。

负责 Boss 库的增删改查。不直接操作 HTTP 请求对象。
"""
from __future__ import annotations

from app.core.exception import BusinessException
from app.core.models import Boss
from app.modules.boss.dao import BossDao
from app.modules.boss.dto import BossCreateReq, BossRsp, BossUpdateReq


class BossService:
    """Boss 库核心服务。"""

    @staticmethod
    def _to_rsp(boss: Boss) -> BossRsp:
        return BossRsp(
            boss_uuid=boss.boss_uuid,
            name=boss.name,
            name_en=boss.name_en,
            zone=boss.zone,
            description=boss.description,
            icon_url=boss.icon_url,
            source_url=boss.source_url,
            created_at=boss.created_at,
            updated_at=boss.updated_at,
        )

    def list_bosses(self, session) -> list[BossRsp]:
        return [self._to_rsp(b) for b in BossDao.list_all(session)]

    def get_boss(self, session, boss_uuid: str) -> BossRsp:
        boss = BossDao.get_by_uuid(session, boss_uuid)
        if boss is None:
            raise BusinessException(code=404, msg=f"Boss 不存在: {boss_uuid}")
        return self._to_rsp(boss)

    def create_boss(self, session, req: BossCreateReq) -> BossRsp:
        if BossDao.get_by_name(session, req.name):
            raise BusinessException(code=400, msg=f"Boss 已存在: {req.name}")
        boss = Boss(
            name=req.name,
            name_en=req.name_en,
            zone=req.zone,
            description=req.description,
            icon_url=req.icon_url,
            source_url=req.source_url,
        )
        BossDao.add(session, boss)
        return self._to_rsp(boss)

    def update_boss(self, session, boss_uuid: str, req: BossUpdateReq) -> BossRsp:
        boss = BossDao.get_by_uuid(session, boss_uuid)
        if boss is None:
            raise BusinessException(code=404, msg=f"Boss 不存在: {boss_uuid}")
        data = req.model_dump(exclude_unset=True)
        if "name" in data and data["name"] != boss.name:
            dup = BossDao.get_by_name(session, data["name"])
            if dup and dup.boss_uuid != boss_uuid:
                raise BusinessException(code=400, msg=f"Boss 已存在: {data['name']}")
        for key, value in data.items():
            setattr(boss, key, value)
        return self._to_rsp(boss)

    def delete_boss(self, session, boss_uuid: str) -> bool:
        boss = BossDao.get_by_uuid(session, boss_uuid)
        if boss is None:
            raise BusinessException(code=404, msg=f"Boss 不存在: {boss_uuid}")
        session.delete(boss)
        return True
