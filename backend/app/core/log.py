"""统一日志模块。

提供 get_logger 工厂，按模块命名，格式化输出、分级（DEBUG/INFO/ERROR）。
日志同时输出到控制台与日志文件（按天滚动，保留最近 30 天）。
所有模块统一使用 get_logger(__name__) 引入。
"""
from __future__ import annotations

import logging
import sys
from logging.handlers import TimedRotatingFileHandler
from typing import TextIO

from app.core.config import BASE_DIR, settings

_configured = False


def _build_handler(fmt: logging.Formatter, stream: TextIO) -> logging.Handler:
    handler = logging.StreamHandler(stream)
    handler.setFormatter(fmt)
    return handler


def _configure() -> None:
    """初始化根日志配置（仅执行一次）。"""
    global _configured
    if _configured:
        return

    cfg = settings.logging
    level = getattr(logging, cfg.level.upper(), logging.INFO)

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    root = logging.getLogger()
    root.setLevel(level)
    root.handlers.clear()

    # 控制台输出
    if cfg.console_enabled:
        root.addHandler(_build_handler(formatter, sys.stdout))

    # 文件输出（按天滚动）
    log_dir = BASE_DIR / cfg.dir
    log_dir.mkdir(parents=True, exist_ok=True)
    file_handler = TimedRotatingFileHandler(
        log_dir / "app.log",
        when="midnight",
        backupCount=30,
        encoding="utf-8",
    )
    file_handler.setFormatter(formatter)
    file_handler.suffix = "%Y-%m-%d"
    root.addHandler(file_handler)

    # 降低第三方库日志噪音
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)

    _configured = True


def get_logger(name: str) -> logging.Logger:
    """获取模块级 logger。"""
    _configure()
    return logging.getLogger(name)
