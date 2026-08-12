"""FastAPI 应用入口。

加载配置/日志，注册模块路由。
注意：建表已改为通过 scripts/init_db.py 手动执行，不再随应用启动自动建表。
"""
from __future__ import annotations

from fastapi import FastAPI

from app.core.config import settings
from app.core.exception import register_exception_handlers
from app.core.log import get_logger
from app.modules.strategy.controller import router as strategy_router
from app.modules.price.controller import router as price_router

logger = get_logger(__name__)


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app.name,
        version=settings.app.version,
    )

    # 注册全局异常处理器
    register_exception_handlers(app)

    # 注册模块路由
    app.include_router(strategy_router, prefix="/api/strategies", tags=["策略"])
    app.include_router(price_router, prefix="/api/prices", tags=["价格"])

    @app.on_event("startup")
    async def on_startup() -> None:
        # 启动时同步 YAML 策略到数据库（建表需先执行 scripts/init_db.py）
        from app.core.database import SessionLocal
        from app.modules.strategy.biz import StrategyBiz

        with SessionLocal() as db:
            StrategyBiz(db).sync_from_yaml()
        logger.info("应用启动完成: %s v%s", settings.app.name, settings.app.version)

    @app.get("/api/health")
    async def health() -> dict:
        return {"code": 0, "msg": "ok", "data": {"status": "up"}}

    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.server.host,
        port=settings.server.port,
        reload=True,
    )
