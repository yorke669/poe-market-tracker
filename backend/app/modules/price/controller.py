"""价格模块路由层（Controller）。

路由入口，参数校验，调用 biz，返回统一响应。不写业务逻辑。
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.response import ok
from app.modules.price.biz import PriceBiz
from app.modules.price.dto import PriceCheckReq, PriceHistoryBatchReq, PriceRefreshReq, PriceSyncReq

router = APIRouter()


@router.get("/{item_name}")
def get_price(item_name: str, server: str = Query("en"), db: Session = Depends(get_db)):
    """获取物品当前价格（?server=en|cn）。"""
    data = PriceBiz(db).get_current_price(item_name, server)
    return ok(data)


@router.get("/by-uuid/{item_uuid}")
def get_price_by_uuid(item_uuid: str, server: str = Query("en"), db: Session = Depends(get_db)):
    """按 item_uuid 获取物品当前价格（?server=en|cn）。"""
    data = PriceBiz(db).get_current_price_by_uuid(item_uuid, server)
    return ok(data)


@router.get("/{item_name}/history")
def get_price_history(
    item_name: str,
    server: str = Query("en"),
    days: int = Query(7, ge=1, le=30),
    db: Session = Depends(get_db),
):
    """获取价格历史（?server=en|cn，默认近 7 天）。"""
    data = PriceBiz(db).get_history(item_name, server, days)
    return ok(data)


@router.post("/refresh")
def refresh_prices(req: PriceRefreshReq, db: Session = Depends(get_db)):
    """手动刷新价格（需登录，暂未接入认证）。"""
    data = PriceBiz(db).refresh(req.strategy_uuid, req.server)
    return ok(data, msg="价格刷新完成")


@router.post("/sync")
def sync_prices(req: PriceSyncReq, db: Session = Depends(get_db)):
    """同步价格（走限流）：指定策略或全部 items。"""
    data = PriceBiz(db).sync(req)
    return ok(data, msg="价格同步完成")


@router.post("/history")
def price_history_batch(req: PriceHistoryBatchReq, db: Session = Depends(get_db)):
    """批量获取价格历史（POST body：item_uuids + server + days）。"""
    data = PriceBiz(db).get_history_batch(req)
    return ok(data)


@router.post("/check")
def check_prices(req: PriceCheckReq, db: Session = Depends(get_db)):
    """校验一组物品名称能否实时从 poe.ninja 查到价格（不入库）。

    用于管理界面逐个 check query_name_en，未命中提示用户修正名称。
    """
    data = PriceBiz(db).check(req)
    return ok(data, msg="校验完成")
