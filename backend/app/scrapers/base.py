"""价格抓取器抽象基类。"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Dict, List, Optional


class BasePriceScraper(ABC):
    """价格抓取器基类。

    所有抓取器需实现 get_price 与 get_chaos_per_divine。
    """

    @abstractmethod
    def get_price(self, query_name_en: str, query_name_cn: str) -> Optional[Dict]:
        """获取单个物品当前价格。

        返回: {"price": float, "currency": "chaos"|"divine"}，或 None（未找到）。
        """
        raise NotImplementedError

    @abstractmethod
    def get_chaos_per_divine(self) -> float:
        """获取当前 1 divine = ? chaos 的汇率。"""
        raise NotImplementedError

    @abstractmethod
    def batch_get_prices(self, items: List[Dict]) -> Dict[str, Dict]:
        """批量获取价格，key 为 query_name_en。"""
        raise NotImplementedError
