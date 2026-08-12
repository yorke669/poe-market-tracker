"""HTTP 客户端封装。

基于 httpx 封装，统一超时与重试逻辑，供 scrapers 抓取复用。
"""
from __future__ import annotations

import time
from typing import Any, Dict

import httpx

from .log import get_logger

logger = get_logger(__name__)


class HttpClient:
    """带超时与重试的 HTTP 客户端。"""

    def __init__(self, timeout: float = 15.0, retry_times: int = 2):
        self._timeout = timeout
        self._retry_times = retry_times

    def get_json(self, url: str, params: Dict[str, Any] | None = None) -> Any:
        """GET 请求并解析 JSON，失败时重试。"""
        last_exc: Exception | None = None
        for attempt in range(self._retry_times + 1):
            try:
                with httpx.Client(
                    timeout=self._timeout, follow_redirects=True, headers={"User-Agent": "poe-strategy-analyzer/0.1"}
                ) as client:
                    resp = client.get(url, params=params)
                    resp.raise_for_status()
                    return resp.json()
            except Exception as exc:  # noqa: BLE001
                last_exc = exc
                logger.warning("HTTP 请求失败 (url=%s, attempt=%s/%s): %s",
                               url, attempt + 1, self._retry_times + 1, exc)
                if attempt < self._retry_times:
                    time.sleep(0.5 * (attempt + 1))
        raise last_exc  # type: ignore[misc]
