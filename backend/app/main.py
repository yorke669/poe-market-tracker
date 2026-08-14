"""FastAPI 应用入口。

加载配置/日志，注册模块路由。
注意：建表已改为通过 scripts/init_db.py 手动执行，不再随应用启动自动建表。
"""
from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.exception import register_exception_handlers
from app.core.log import get_logger
from app.modules.strategy.controller import router as strategy_router
from app.modules.price.controller import router as price_router
from app.modules.item.controller import router as item_router
from app.modules.boss.controller import router as boss_router
from app.modules.itemdrop.controller import router as itemdrop_router
from app.modules.sync.controller import router as sync_router

logger = get_logger(__name__)


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app.name,
        version=settings.app.version,
    )

    # 注册全局异常处理器
    register_exception_handlers(app)

    # CORS：允许前端本地开发/静态页跨域访问
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # 注册模块路由
    app.include_router(strategy_router, prefix="/api/strategies", tags=["策略"])
    app.include_router(price_router, prefix="/api/prices", tags=["价格"])
    app.include_router(item_router, prefix="/api/items", tags=["物品库"])
    app.include_router(boss_router, prefix="/api/bosses", tags=["Boss库"])
    app.include_router(itemdrop_router, prefix="/api/item-drops", tags=["掉率来源"])
    app.include_router(sync_router, prefix="/api", tags=["同步配置"])

    @app.on_event("startup")
    async def on_startup() -> None:
        # 加载后台价格同步配置并启动调度器（按 app_settings 的开关/周期）
        from app.core.database import SessionLocal
        from app.modules.sync.service import SyncService

        with SessionLocal() as session:
            SyncService.start_on_boot(session)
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
