"""数据库连接与事务管理。

使用 SQLAlchemy create_engine 配置连接池，提供会话工厂、get_db 依赖与事务上下文。
"""
from __future__ import annotations

from contextlib import contextmanager
from typing import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from .config import settings
from .log import get_logger
from .models import Base

logger = get_logger(__name__)


def _create_engine():
    db = settings.database
    logger.info("初始化数据库连接池: pool_size=%s max_overflow=%s", db.pool_size, db.max_overflow)
    return create_engine(
        db.url,
        pool_size=db.pool_size,
        max_overflow=db.max_overflow,
        pool_recycle=db.pool_recycle,
        pool_pre_ping=db.pool_pre_ping,
        future=True,
    )


engine = _create_engine()

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)


def init_db() -> None:
    """创建所有表。"""
    logger.info("开始建表 ...")
    Base.metadata.create_all(bind=engine)
    logger.info("建表完成")


def get_db() -> Iterator[Session]:
    """FastAPI 依赖：提供数据库会话。"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@contextmanager
def transaction(session: Session) -> Iterator[Session]:
    """事务上下文：正常 commit，异常 rollback。"""
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
