"""物品库模块 HTTP 接口。"""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.response import ok
from app.modules.item.biz import ItemBiz
from app.modules.item.dto import ItemCreateReq, ItemUpdateReq

router = APIRouter()


@router.get("")
def list_items(
    page: int = 1,
    page_size: int = 20,
    name_cn: str | None = None,
    name_en: str | None = None,
    item_type_en: str | None = None,
    check_status: str | None = None,
    db: Session = Depends(get_db),
):
    """物品库列表（分页查询）。"""
    from app.modules.item.dto import ItemListReq

    req = ItemListReq(
        page=page,
        page_size=page_size,
        name_cn=name_cn,
        name_en=name_en,
        item_type_en=item_type_en,
        check_status=check_status,
    )
    data = ItemBiz(db).list(req)
    return ok(data, msg="ok")


@router.get("/type-stats")
def get_type_stats(db: Session = Depends(get_db)):
    """获取物品类型统计（所有数据）。"""
    data = ItemBiz(db).get_type_stats()
    return ok(data, msg="ok")


@router.get("/type-options")
def list_type_options():
    """内置类型选项列表（PoE 1 全类型，下拉选择自动带出中英文）。"""
    data = ItemBiz(None).list_type_options()
    return ok(data, msg="ok")


@router.get("/type-groups")
def list_type_groups():
    """类型侧栏分组（按 Ninja 顺序：GENERAL/EQUIPMENT & GEMS/ATLAS/CRAFTING）。"""
    data = ItemBiz(None).list_type_groups()
    return ok(data, msg="ok")


@router.get("/{item_uuid}")
def get_item(item_uuid: str, db: Session = Depends(get_db)):
    """按 item_uuid 查询单个物品。"""
    data = ItemBiz(db).get(item_uuid)
    return ok(data, msg="ok")


@router.post("")
def create_item(req: ItemCreateReq, db: Session = Depends(get_db)):
    """新增物品。"""
    data = ItemBiz(db).create(req)
    return ok(data, msg="新增成功")


@router.put("/{item_uuid}")
def update_item(item_uuid: str, req: ItemUpdateReq, db: Session = Depends(get_db)):
    """更新物品（仅更新非空字段）。"""
    data = ItemBiz(db).update(item_uuid, req)
    return ok(data, msg="更新成功")


@router.delete("/{item_uuid}")
def delete_item(item_uuid: str, db: Session = Depends(get_db)):
    """删除物品。"""
    data = ItemBiz(db).delete(item_uuid)
    return ok(data, msg="删除成功")
