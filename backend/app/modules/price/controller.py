"""价格模块路由层（Controller）。

路由入口，参数校验，调用 biz，返回统一响应。不写业务逻辑。
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.response import ok
from app.modules.price.biz import PriceBiz
from app.modules.price.dto import PriceRefreshReq

router = APIRouter()


@router.get("/{item_name}")
def get_price(item_name: str, server: str = Query("en"), db: Session = Depends(get_db)):
    """获取物品当前价格（?server=en|cn）。"""
    data = PriceBiz(db).get_current_price(item_name, server)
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
    data = PriceBiz(db).refresh(req.strategy_name, req.server)
    return ok(data, msg="价格刷新完成")
