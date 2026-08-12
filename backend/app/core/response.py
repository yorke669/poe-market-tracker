"""统一响应封装。

所有接口返回 {code, msg, data} 结构。
"""
from __future__ import annotations

from typing import Any, Dict


def ok(data: Any = None, msg: str = "success") -> Dict[str, Any]:
    """成功响应。"""
    return {"code": 0, "msg": msg, "data": data}


def fail(code: int, msg: str) -> Dict[str, Any]:
    """失败响应。"""
    return {"code": code, "msg": msg, "data": None}
