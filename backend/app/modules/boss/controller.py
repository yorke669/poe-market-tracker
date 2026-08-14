"""Boss 库模块 HTTP 接口。"""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.response import ok
from app.modules.boss.biz import BossBiz
from app.modules.boss.dto import BossCreateReq, BossUpdateReq

router = APIRouter()


@router.get("")
def list_bosses(db: Session = Depends(get_db)):
    """Boss 库列表。"""
    data = BossBiz(db).list()
    return ok(data, msg="ok")


@router.get("/{boss_uuid}")
def get_boss(boss_uuid: str, db: Session = Depends(get_db)):
    """按 boss_uuid 查询单个 Boss。"""
    data = BossBiz(db).get(boss_uuid)
    return ok(data, msg="ok")


@router.post("")
def create_boss(req: BossCreateReq, db: Session = Depends(get_db)):
    """新增 Boss（逐个手动录入）。"""
    data = BossBiz(db).create(req)
    return ok(data, msg="新增成功")


@router.put("/{boss_uuid}")
def update_boss(boss_uuid: str, req: BossUpdateReq, db: Session = Depends(get_db)):
    """更新 Boss（仅更新非空字段）。"""
    data = BossBiz(db).update(boss_uuid, req)
    return ok(data, msg="更新成功")


@router.delete("/{boss_uuid}")
def delete_boss(boss_uuid: str, db: Session = Depends(get_db)):
    """删除 Boss。"""
    data = BossBiz(db).delete(boss_uuid)
    return ok(data, msg="删除成功")
