"""策略模块路由层（Controller）。

路由入口，参数校验，调用 biz，返回统一响应。不写业务逻辑。
"""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.response import ok
from app.modules.strategy.biz import StrategyBiz
from app.modules.strategy.dto import StrategyUpsertReq

router = APIRouter()


@router.get("")
def list_strategies(db: Session = Depends(get_db)):
    """获取策略列表。"""
    data = StrategyBiz(db).list_strategies()
    return ok(data)


@router.get("/{name}")
def get_strategy(name: str, db: Session = Depends(get_db)):
    """获取策略详情（通过 name）。"""
    data = StrategyBiz(db).get_strategy(name)
    return ok(data)


@router.post("")
def upsert_strategy(req: StrategyUpsertReq, db: Session = Depends(get_db)):
    """创建策略（name 重复则更新）。"""
    data = StrategyBiz(db).upsert_strategy(req)
    return ok(data, msg="策略已保存")


@router.put("/{name}")
def update_strategy(name: str, req: StrategyUpsertReq, db: Session = Depends(get_db)):
    """更新策略（要求 name 一致）。"""
    if name != req.name:
        from app.core.exception import BusinessException
        raise BusinessException(code=1, msg="URL 中的 name 与请求体 name 不一致")
    data = StrategyBiz(db).upsert_strategy(req)
    return ok(data, msg="策略已更新")


@router.delete("/{name}")
def delete_strategy(name: str, db: Session = Depends(get_db)):
    """删除策略。"""
    StrategyBiz(db).delete_strategy(name)
    return ok(None, msg="策略已删除")
