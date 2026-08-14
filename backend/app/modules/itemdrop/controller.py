"""物品掉率来源模块 HTTP 接口。"""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.response import ok
from app.modules.itemdrop.biz import ItemDropBiz
from app.modules.itemdrop.dto import ItemDropCreateReq, ItemDropUpdateReq

router = APIRouter()


@router.get("")
def list_drops(item_uuid: str | None = None, boss_uuid: str | None = None, db: Session = Depends(get_db)):
    """掉落记录列表，可按 item_uuid / boss_uuid 筛选。"""
    data = ItemDropBiz(db).list(item_uuid, boss_uuid)
    return ok(data, msg="ok")


@router.post("")
def create_drop(req: ItemDropCreateReq, db: Session = Depends(get_db)):
    """新增掉落记录（物品→boss 关联）。"""
    data = ItemDropBiz(db).create(req)
    return ok(data, msg="新增成功")


@router.put("/{drop_id}")
def update_drop(drop_id: int, req: ItemDropUpdateReq, db: Session = Depends(get_db)):
    """更新掉落记录。"""
    data = ItemDropBiz(db).update(drop_id, req)
    return ok(data, msg="更新成功")


@router.delete("/{drop_id}")
def delete_drop(drop_id: int, db: Session = Depends(get_db)):
    """删除掉落记录。"""
    data = ItemDropBiz(db).delete(drop_id)
    return ok(data, msg="删除成功")
