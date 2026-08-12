"""全局配置加载模块。

从 config/settings.yaml 加载应用配置，提供全局单例配置对象。
支持通过环境变量覆盖（可选）。
"""
from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

import yaml
from pydantic import BaseModel

# backend 根目录
BASE_DIR = Path(__file__).resolve().parent.parent.parent


class DatabaseConfig(BaseModel):
    """数据库连接配置"""

    url: str
    pool_size: int = 10
    max_overflow: int = 20
    pool_recycle: int = 3600
    pool_pre_ping: bool = True


class ServerConfig(BaseModel):
    host: str = "0.0.0.0"
    port: int = 8000


class AppConfig(BaseModel):
    name: str = "POE Strategy Analyzer"
    version: str = "0.1.0"


class ScraperConfig(BaseModel):
    update_interval: int = 30
    default_server: str = "en"
    default_league: str = "allflame"
    mock_enabled: bool = False


class LoggingConfig(BaseModel):
    level: str = "INFO"
    dir: str = "logs"
    console_enabled: bool = True


class PoeNinjaConfig(BaseModel):
    base_url: str = "https://poe.ninja/api/data"
    timeout_seconds: int = 15
    retry_times: int = 2


class Settings(BaseModel):
    app: AppConfig = AppConfig()
    server: ServerConfig = ServerConfig()
    database: DatabaseConfig
    scraper: ScraperConfig = ScraperConfig()
    poe_ninja: PoeNinjaConfig = PoeNinjaConfig()
    logging: LoggingConfig = LoggingConfig()

    @classmethod
    def load(cls) -> "Settings":
        """从 settings.yaml 加载配置，支持 DATABASE_URL 环境变量覆盖。"""
        cfg_path = BASE_DIR / "config" / "settings.yaml"
        with open(cfg_path, "r", encoding="utf-8") as f:
            raw = yaml.safe_load(f) or {}

        # 环境变量覆盖数据库 URL
        env_url = os.getenv("DATABASE_URL")
        if env_url:
            raw.setdefault("database", {})
            raw["database"]["url"] = env_url

        return cls.model_validate(raw)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """获取全局配置单例。"""
    return Settings.load()


settings = get_settings()
