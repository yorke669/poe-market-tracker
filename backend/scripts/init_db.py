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
    tables = Base.metadata.tables.keys()
    logger.info("建表完成，共 %s 张表: %s", len(tables), ", ".join(tables))


if __name__ == "__main__":
    sys.exit(main())
