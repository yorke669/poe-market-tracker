"""HTTP 客户端封装。

基于 httpx 封装，统一超时与重试逻辑，供 scrapers 抓取复用。
每次请求/响应都会记录日志（method、url、params、headers、耗时、status、body 摘要），
便于排查；body 超长自动截断，敏感请求头（Authorization/Cookie 等）脱敏。
日志走统一 app.log（控制台 + 文件，按天滚动）。
"""
from __future__ import annotations

import time
from typing import Any, Dict

import httpx

from .log import get_logger

# 4xx 客户端错误属于确定性失败（如 404 type 不存在），重试无意义，直接抛出。
_RETRYABLE = (httpx.TimeoutException, httpx.TransportError, httpx.NetworkError,
              httpx.ConnectError, httpx.ReadError, httpx.RemoteProtocolError)
_NON_RETRYABLE_STATUS = range(400, 500)

# 日志记录控制
_BODY_MAX_CHARS = 500  # 请求/响应体最多记录的字符数
_SENSITIVE_HEADERS = {"authorization", "cookie", "x-api-key", "proxy-authorization"}

logger = get_logger(__name__)


def _mask_headers(headers) -> Dict[str, str]:
    """脱敏敏感请求头，返回可安全打印的 dict。"""
    return {
        k: ("***" if k.lower() in _SENSITIVE_HEADERS else v)
        for k, v in headers.items()
    }


def _truncate(text: Any, limit: int = _BODY_MAX_CHARS) -> str:
    """截断超长文本，用于日志展示。"""
    if text is None:
        return ""
    text = str(text)
    if len(text) <= limit:
        return text
    return text[:limit] + f"...(truncated, total={len(text)} chars)"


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
                    request = client.build_request("GET", url, params=params)
                    # 请求日志
                    self._log_request(request, attempt)

                    start = time.monotonic()
                    resp = client.send(request)
                    elapsed_ms = (time.monotonic() - start) * 1000

                    # 响应日志（含状态码、响应头、body 摘要）
                    self._log_response(resp, elapsed_ms)

                    resp.raise_for_status()
                    return resp.json()
            except httpx.HTTPStatusError as exc:
                # 4xx（如 404）确定性失败，不重试，直接抛出
                if exc.response is not None and exc.response.status_code in _NON_RETRYABLE_STATUS:
                    raise exc
                last_exc = exc
                logger.warning("HTTP 请求失败 (url=%s, attempt=%s/%s): %s",
                               url, attempt + 1, self._retry_times + 1, exc)
                if attempt < self._retry_times:
                    time.sleep(0.5 * (attempt + 1))
            except _RETRYABLE as exc:
                last_exc = exc
                logger.warning("HTTP 请求失败 (url=%s, attempt=%s/%s): %s",
                               url, attempt + 1, self._retry_times + 1, exc)
                if attempt < self._retry_times:
                    time.sleep(0.5 * (attempt + 1))
        raise last_exc  # type: ignore[misc]

    @staticmethod
    def _log_request(request: httpx.Request, attempt: int) -> None:
        """记录请求日志：method、url、请求头、请求体摘要。"""
        body = request.content.decode("utf-8", errors="replace") if request.content else ""
        logger.info(
            "HTTP REQ  | attempt=%s | %s %s | headers=%s | body=%s",
            attempt + 1,
            request.method,
            str(request.url),
            _mask_headers(request.headers),
            _truncate(body),
        )

    @staticmethod
    def _log_response(resp: httpx.Response, elapsed_ms: float) -> None:
        """记录响应日志：状态码、耗时、响应头、body 摘要。"""
        # resp.text 与 resp.json() 均基于已缓存 body，可安全读取
        body = resp.text if resp.content else ""
        logger.info(
            "HTTP RESP | status=%s | elapsed_ms=%.1f | url=%s | headers=%s | body=%s",
            resp.status_code,
            elapsed_ms,
            str(resp.url),
            _mask_headers(resp.headers),
            _truncate(body),
        )
