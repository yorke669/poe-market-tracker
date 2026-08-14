"""数据库建表脚本。

手动执行建表（不再随应用启动自动建表）：
    cd backend && uv run python scripts/init_db.py

如需重建（先删后建）：
    uv run python scripts/init_db.py --drop
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

# 将 backend 根目录加入模块搜索路径，确保 import app.* 可用
BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

from app.core import models  # noqa: F401  确保所有表定义已注册到 Base.metadata
from app.core.database import Base, engine
from app.core.log import get_logger

logger = get_logger(__name__)


def _migrate() -> None:
    """轻量 schema 迁移：为已存在的表补充新增列（create_all 不会加列）。"""
    from sqlalchemy import inspect, text

    inspector = inspect(engine)
    # strategies 增加 strategy_uuid（对外业务标识，替代 int id）
    if "strategies" in inspector.get_table_names():
        cols = {c["name"] for c in inspector.get_columns("strategies")}
        if "strategy_uuid" not in cols:
            logger.info("迁移: 为 strategies 添加 strategy_uuid 列并回填")
            with engine.begin() as conn:
                conn.execute(text("ALTER TABLE strategies ADD COLUMN strategy_uuid VARCHAR(32) NULL"))
                # 回填：旧数据生成 32 位 hex（PostgreSQL md5）
                conn.execute(text(
                    "UPDATE strategies SET strategy_uuid = md5(random()::text || clock_timestamp()::text) "
                    "WHERE strategy_uuid IS NULL OR strategy_uuid = ''"
                ))
                conn.execute(text("CREATE UNIQUE INDEX IF NOT EXISTS ux_strategies_uuid ON strategies (strategy_uuid)"))

    # strategy_items.strategy_id → strategy_uuid（关联 strategies.strategy_uuid）
    if "strategy_items" in inspector.get_table_names() and "strategies" in inspector.get_table_names():
        s_cols = {c["name"] for c in inspector.get_columns("strategy_items")}
        if "strategy_id" in s_cols and "strategy_uuid" not in s_cols:
            logger.info("迁移: strategy_items 增加 strategy_uuid 列并从 strategy_id 回填")
            with engine.begin() as conn:
                conn.execute(text("ALTER TABLE strategy_items ADD COLUMN strategy_uuid VARCHAR(32) NULL"))
                # 回填：strategy_items.strategy_id -> strategies.id -> strategies.strategy_uuid
                conn.execute(text(
                    "UPDATE strategy_items si SET strategy_uuid = st.strategy_uuid "
                    "FROM strategies st WHERE si.strategy_id = st.id"
                ))
                # 删除旧 strategy_id 列（PostgreSQL 支持 DROP COLUMN）
                conn.execute(text("ALTER TABLE strategy_items DROP COLUMN strategy_id"))

    # strategy_items 去冗余迁移：
    #   1) 若有旧冗余字段，先确保 item_uuid 存在，并按 query_name_en 匹配 items.name_en 回填 item_uuid
    #   2) 删除冗余展示字段（item_name/query_name_en/query_name_cn/icon_url/item_type_en/item_type_cn）
    if "strategy_items" in inspector.get_table_names():
        cols = {c["name"] for c in inspector.get_columns("strategy_items")}
        redundant = {"item_name", "query_name_en", "query_name_cn", "icon_url", "item_type_en", "item_type_cn", "item_type"}.intersection(cols)
        has_uuid = "item_uuid" in cols
        if redundant or not has_uuid:
            logger.info("迁移: strategy_items 去冗余，回填 item_uuid，删除冗余字段 %s", sorted(redundant))
            with engine.begin() as conn:
                # 确保 item_uuid 列存在
                if not has_uuid:
                    conn.execute(text("ALTER TABLE strategy_items ADD COLUMN item_uuid VARCHAR(32) NULL"))
                # 旧数据回填：按 query_name_en（或 item_name）匹配 items.name_en
                if "query_name_en" in redundant or "item_name" in redundant:
                    conn.execute(text(
                        "UPDATE strategy_items si SET item_uuid = i.item_uuid "
                        "FROM items i "
                        "WHERE si.item_uuid IS NULL "
                        "AND (si.query_name_en = i.name_en OR si.item_name = i.name_en OR si.item_name = i.name_cn)"
                    ))
                # 删除冗余字段
                drop_cols = redundant.intersection(
                    {"item_name", "query_name_en", "query_name_cn", "icon_url", "item_type_en", "item_type_cn", "item_type"}
                )
                for c in drop_cols:
                    conn.execute(text(f"ALTER TABLE strategy_items DROP COLUMN {c}"))

    # items 增加同步时间字段（国际服/国服）
    if "items" in inspector.get_table_names():
        cols = {c["name"] for c in inspector.get_columns("items")}
        for col in ("last_sync_time_en", "last_sync_time_cn"):
            if col not in cols:
                logger.info("迁移: 为 items 添加 %s 列", col)
                with engine.begin() as conn:
                    conn.execute(text(f"ALTER TABLE items ADD COLUMN {col} TIMESTAMP NULL"))

    # items 增加检测状态字段（国际服/国服）
    if "items" in inspector.get_table_names():
        cols = {c["name"] for c in inspector.get_columns("items")}
        text_cols = {"check_status_en": "VARCHAR(20) NULL", "check_status_cn": "VARCHAR(20) NULL"}
        time_cols = {"check_time_en": "TIMESTAMP NULL", "check_time_cn": "TIMESTAMP NULL"}
        for col, ddl in {**text_cols, **time_cols}.items():
            if col not in cols:
                logger.info("迁移: 为 items 添加 %s 列", col)
                with engine.begin() as conn:
                    conn.execute(text(f"ALTER TABLE items ADD COLUMN {col} {ddl}"))

    # price_history 增加 item_uuid 关联字段，并按 items.name_en 回填
    if "price_history" in inspector.get_table_names():
        cols = {c["name"] for c in inspector.get_columns("price_history")}
        if "item_uuid" not in cols:
            logger.info("迁移: 为 price_history 添加 item_uuid 列并回填")
            with engine.begin() as conn:
                conn.execute(text("ALTER TABLE price_history ADD COLUMN item_uuid VARCHAR(32) NULL"))
                if "items" in inspector.get_table_names():
                    conn.execute(text(
                        "UPDATE price_history ph SET item_uuid = i.item_uuid "
                        "FROM items i WHERE ph.item_uuid IS NULL AND ph.item_name_en = i.name_en"
                    ))

    # items.item_type → item_type_en / item_type_cn
    if "items" in inspector.get_table_names():
        cols = {c["name"] for c in inspector.get_columns("items")}
        if "item_type" in cols and "item_type_en" not in cols:
            logger.info("迁移: items.item_type 拆分为 item_type_en / item_type_cn")
            with engine.begin() as conn:
                conn.execute(text("ALTER TABLE items ADD COLUMN item_type_en VARCHAR(50) NULL"))
                conn.execute(text("ALTER TABLE items ADD COLUMN item_type_cn VARCHAR(50) NULL"))
                conn.execute(text("UPDATE items SET item_type_en = item_type"))
                conn.execute(text("ALTER TABLE items DROP COLUMN item_type"))


def main() -> None:
    parser = argparse.ArgumentParser(description="POE 数据库建表脚本")
    parser.add_argument(
        "--drop",
        action="store_true",
        help="先删除所有已存在的表再重建（危险操作，需谨慎）",
    )
    args = parser.parse_args()

    if args.drop:
        logger.warning("将删除数据库中的所有表并重建 ...")
        Base.metadata.drop_all(bind=engine)
        logger.info("旧表已删除")

    logger.info("开始建表 ...")
    Base.metadata.create_all(bind=engine)
    _migrate()
    tables = Base.metadata.tables.keys()
    logger.info("建表完成，共 %s 张表: %s", len(tables), ", ".join(tables))


if __name__ == "__main__":
    sys.exit(main())
