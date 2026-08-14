"""全局配置加载模块。

配置加载优先级（低 → 高）：
1. config/settings.yaml  基础配置（非敏感项）
2. .env 文件 / 环境变量  敏感项（数据库密码等）与覆盖项

.env 变量命名规则：APP_ 前缀 + 大写下划线路径。
例如 APP_DATABASE_URL 覆盖 database.url；APP_DATABASE_POOL_SIZE 覆盖 database.pool_size。
同时兼容旧变量 DATABASE_URL。
"""
from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

import yaml
from dotenv import load_dotenv
from pydantic import BaseModel

# backend 根目录
BASE_DIR = Path(__file__).resolve().parent.parent.parent

# 加载 backend/.env（若存在），再加载环境变量
load_dotenv(BASE_DIR / ".env", override=False)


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
    default_league: str = "Allflame"
    mock_enabled: bool = False


class LoggingConfig(BaseModel):
    level: str = "INFO"
    dir: str = "logs"
    console_enabled: bool = True


class PoeNinjaConfig(BaseModel):
    base_url: str = "https://poe.ninja/poe1/api/economy"
    timeout_seconds: int = 15
    retry_times: int = 2


class Settings(BaseModel):
    app: AppConfig = AppConfig()
    server: ServerConfig = ServerConfig()
    database: DatabaseConfig
    scraper: ScraperConfig = ScraperConfig()
    poe_ninja: PoeNinjaConfig = PoeNinjaConfig()
    logging: LoggingConfig = LoggingConfig()

    @staticmethod
    def _env_overrides() -> dict:
        """收集 APP_ 前缀环境变量为嵌套 dict。

        层级用双下划线 __ 分隔，字段名保持原样（区分大小写按小写处理）。
        例：APP_DATABASE__URL          → {"database": {"url": "..."}}
            APP_DATABASE__POOL_SIZE    → {"database": {"pool_size": "..."}}
            APP_SCRAPER__MOCK_ENABLED  → {"scraper": {"mock_enabled": "true"}}
        同时兼容 DATABASE_URL。
        """
        out: dict = {}
        for key, value in os.environ.items():
            if key == "DATABASE_URL":
                out.setdefault("database", {})["url"] = value
            elif key.startswith("APP_"):
                # APP_DATABASE__POOL_SIZE -> ["database", "POOL_SIZE"]
                parts = key[4:].split("__")
                node = out
                for part in parts[:-1]:
                    node = node.setdefault(part.lower(), {})
                node[parts[-1].lower()] = value
        return out

    @classmethod
    def load(cls) -> "Settings":
        """从 settings.yaml 加载，再用 .env / 环境变量覆盖（env 优先）。"""
        cfg_path = BASE_DIR / "config" / "settings.yaml"
        with open(cfg_path, "r", encoding="utf-8") as f:
            raw = yaml.safe_load(f) or {}

        # 合并 env 覆盖（env 优先级更高）
        overrides = cls._env_overrides()

        def _merge(base, override):
            for k, v in override.items():
                if isinstance(v, dict) and isinstance(base.get(k), dict):
                    _merge(base[k], v)
                else:
                    base[k] = v

        _merge(raw, overrides)
        return cls.model_validate(raw)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """获取全局配置单例。"""
    return Settings.load()


settings = get_settings()
