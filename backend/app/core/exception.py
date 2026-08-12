"""统一异常模块。

定义业务异常 BusinessException 及 FastAPI 全局异常处理器，统一错误返回格式。
"""
from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from .log import get_logger
from .response import fail

logger = get_logger(__name__)


class BusinessException(Exception):
    """业务异常，携带错误码与提示信息。"""

    def __init__(self, code: int = 1, msg: str = "业务异常"):
        self.code = code
        self.msg = msg
        super().__init__(msg)


def register_exception_handlers(app: FastAPI) -> None:
    """向 FastAPI 应用注册全局异常处理器。"""

    @app.exception_handler(BusinessException)
    async def business_exception_handler(_: Request, exc: BusinessException) -> JSONResponse:
        logger.warning("业务异常: code=%s msg=%s", exc.code, exc.msg)
        return JSONResponse(
            status_code=200,
            content=fail(code=exc.code, msg=exc.msg),
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(_: Request, exc: RequestValidationError) -> JSONResponse:
        errors = exc.errors()
        first = errors[0] if errors else {}
        loc = ".".join(str(x) for x in first.get("loc", []))
        msg = f"参数校验失败: {loc} {first.get('msg', '')}"
        logger.warning("参数校验失败: %s", errors)
        return JSONResponse(
            status_code=200,
            content=fail(code=1, msg=msg),
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(_: Request, exc: Exception) -> JSONResponse:
        logger.exception("未处理异常: %s", exc)
        return JSONResponse(
            status_code=200,
            content=fail(code=500, msg="服务器内部错误"),
        )
