"""策略模块路由层（Controller）。

路由入口，参数校验，调用 biz，返回统一响应。不写业务逻辑。
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.response import ok
from app.modules.strategy.biz import StrategyBiz
from app.modules.strategy.dto import StrategyUpsertReq

router = APIRouter()


def _server_param(server: str) -> str:
    """校验 server 参数：en/cn。"""
    from app.core.exception import BusinessException
    if server not in ("en", "cn"):
        raise BusinessException(code=1, msg=f"不支持的 server: {server}")
    return server


@router.get("")
def list_strategies(
    server: str = Query("en", description="en=国际服 / cn=国服"),
    db: Session = Depends(get_db),
):
    """获取策略列表。"""
    _server_param(server)
    data = StrategyBiz(db).list_strategies(server)
    return ok(data)


@router.get("/{strategy_uuid}")
def get_strategy(
    strategy_uuid: str,
    server: str = Query("en", description="en=国际服 / cn=国服"),
    db: Session = Depends(get_db),
):
    """获取策略详情（通过 strategy_uuid），按 server 返回物品同步时间。"""
    _server_param(server)
    data = StrategyBiz(db).get_strategy(strategy_uuid, server)
    return ok(data)


@router.post("")
def upsert_strategy(req: StrategyUpsertReq, db: Session = Depends(get_db)):
    """创建策略（name 重复则更新）。"""
    data = StrategyBiz(db).upsert_strategy(req)
    return ok(data, msg="策略已保存")


@router.put("/{strategy_uuid}")
def update_strategy(strategy_uuid: str, req: StrategyUpsertReq, db: Session = Depends(get_db)):
    """更新策略（按 strategy_uuid，要求策略存在且 name 不变）。"""
    from app.core.exception import BusinessException
    existing = StrategyBiz(db).get_strategy(strategy_uuid, "en")
    if existing.name != req.name:
        raise BusinessException(code=1, msg="URL 中的 strategy_uuid 对应策略与请求体 name 不一致")
    data = StrategyBiz(db).upsert_strategy(req)
    return ok(data, msg="策略已更新")


@router.delete("/{strategy_uuid}")
def delete_strategy(strategy_uuid: str, db: Session = Depends(get_db)):
    """删除策略。"""
    StrategyBiz(db).delete_strategy(strategy_uuid)
    return ok(None, msg="策略已删除")
