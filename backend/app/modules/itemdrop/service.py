"""物品掉率来源模块服务层（核心业务逻辑）。

负责物品↔boss 掉落关联的增删改查，并校验关联的 item/boss 存在。
"""
from __future__ import annotations

from app.core.exception import BusinessException
from app.core.models import ItemDrop
from app.modules.boss.dao import BossDao
from app.modules.item.dao import ItemDao
from app.modules.itemdrop.dao import ItemDropDao
from app.modules.itemdrop.dto import ItemDropCreateReq, ItemDropRsp, ItemDropUpdateReq


class ItemDropService:
    """物品掉率来源核心服务。"""

    @staticmethod
    def _to_rsp(drop: ItemDrop) -> ItemDropRsp:
        return ItemDropRsp(
            id=drop.id,
            item_uuid=drop.item_uuid,
            drop_source=drop.drop_source,
            boss_uuid=drop.boss_uuid,
            drop_rate=drop.drop_rate,
            drop_rate_confidence=drop.drop_rate_confidence,
            drop_item_level=drop.drop_item_level,
            note=drop.note,
            updated_at=drop.updated_at,
        )

    @staticmethod
    def _validate_refs(session, req) -> None:
        """校验关联的 item/boss 存在。"""
        if ItemDao.get_by_uuid(session, req.item_uuid) is None:
            raise BusinessException(code=400, msg=f"物品不存在: {req.item_uuid}")
        if req.drop_source == "boss":
            if not req.boss_uuid:
                raise BusinessException(code=400, msg="drop_source=boss 时必须提供 boss_uuid")
            if BossDao.get_by_uuid(session, req.boss_uuid) is None:
                raise BusinessException(code=400, msg=f"Boss 不存在: {req.boss_uuid}")
        elif req.boss_uuid:
            raise BusinessException(code=400, msg="drop_source 非 boss 时不能填 boss_uuid")

    def list_drops(self, session, item_uuid: str | None = None, boss_uuid: str | None = None) -> list[ItemDropRsp]:
        if item_uuid:
            rows = ItemDropDao.list_by_item(session, item_uuid)
        elif boss_uuid:
            rows = ItemDropDao.list_by_boss(session, boss_uuid)
        else:
            rows = ItemDropDao.list_all(session)
        return [self._to_rsp(r) for r in rows]

    def create_drop(self, session, req: ItemDropCreateReq) -> ItemDropRsp:
        self._validate_refs(session, req)
        drop = ItemDrop(
            item_uuid=req.item_uuid,
            drop_source=req.drop_source,
            boss_uuid=req.boss_uuid,
            drop_rate=req.drop_rate,
            drop_rate_confidence=req.drop_rate_confidence,
            drop_item_level=req.drop_item_level,
            note=req.note,
        )
        ItemDropDao.add(session, drop)
        return self._to_rsp(drop)

    def update_drop(self, session, drop_id: int, req: ItemDropUpdateReq) -> ItemDropRsp:
        drop = ItemDropDao.get_by_id(session, drop_id)
        if drop is None:
            raise BusinessException(code=404, msg=f"掉落记录不存在: {drop_id}")
        data = req.model_dump(exclude_unset=True)
        # 若涉及关联变更，先校验
        if "item_uuid" in data and data["item_uuid"]:
            if ItemDao.get_by_uuid(session, data["item_uuid"]) is None:
                raise BusinessException(code=400, msg=f"物品不存在: {data['item_uuid']}")
        source = data.get("drop_source", drop.drop_source)
        boss_uuid = data.get("boss_uuid", drop.boss_uuid)
        if source == "boss":
            if not boss_uuid:
                raise BusinessException(code=400, msg="drop_source=boss 时必须提供 boss_uuid")
            if BossDao.get_by_uuid(session, boss_uuid) is None:
                raise BusinessException(code=400, msg=f"Boss 不存在: {boss_uuid}")
        for key, value in data.items():
            setattr(drop, key, value)
        return self._to_rsp(drop)

    def delete_drop(self, session, drop_id: int) -> bool:
        drop = ItemDropDao.get_by_id(session, drop_id)
        if drop is None:
            raise BusinessException(code=404, msg=f"掉落记录不存在: {drop_id}")
        session.delete(drop)
        return True
