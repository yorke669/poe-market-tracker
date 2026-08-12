"""国际服价格抓取器（poe.ninja）。

从 poe.ninja 拉取物品价格与 Divine Orb 汇率。
设计文档 4.3：入库换算 - divine 原价→divine/chaos×汇率；chaos 原价→chaos/divine÷汇率。
"""
from __future__ import annotations

from typing import Dict, List, Optional

from app.core.client import HttpClient
from app.core.config import settings
from app.core.log import get_logger
from app.scrapers.base import BasePriceScraper

logger = get_logger(__name__)

# poe.ninja items 接口的 type 参数（按物品可能所在类别轮询）
ITEM_TYPES = ["Unique", "UniqueAccessory", "UniqueArmour", "UniqueWeapon",
              "UniqueJewel", "UniqueFlask", "UniqueRelic", "DivinationCard",
              "Currency", "Fragment", "Tattoo", "Scarab", "Memory"]


# 无外网环境下的 mock 价格数据（key=query_name_en，value=(chaos, divine)）
MOCK_PRICES: Dict[str, tuple[float, float]] = {
    "Reality Fragment": (120.0, 1.6),
    "Unidentified Impossible Escape (iLvl 87)": (40.0, 0.55),
    "Viridi's Veil": (35.0, 0.48),
    "Grace of the Goddess": (28.0, 0.38),
    "Progenesis": (95.0, 1.3),
    "Awakened Empower Support (Lvl 1)": (180.0, 2.5),
    "Awakened Enhance Support (Lvl 1)": (55.0, 0.75),
    "Awakened Enlighten Support (Lvl 1)": (75.0, 1.05),
    "Eclipse Support (Lvl 1)": (22.0, 0.3),
    "Shiny Reliquary Key": (65.0, 0.9),
    "Curio of Potential": (88.0, 1.2),
    "Invert the Rules Support (Lvl 1)": (30.0, 0.42),
    "Orb of Conflict": (18.0, 0.25),
}
# Divine Orb 汇率（1 divine = ? chaos）
MOCK_CHAOS_PER_DIVINE = 73.0


class PoeNinjaScraper(BasePriceScraper):
    """poe.ninja 国际服抓取实现（含 mock 降级）。"""

    def __init__(self):
        cfg = settings.poe_ninja
        self.base_url = cfg.base_url
        self.league = settings.scraper.default_league
        self.mock_enabled = settings.scraper.mock_enabled
        if self.mock_enabled:
            logger.warning("已启用 mock 价格模式（外网不可用时用内置测试数据）")
        self.client = HttpClient(
            timeout=cfg.timeout_seconds, retry_times=cfg.retry_times
        )
        self._cache: Dict[str, Dict[str, Dict]] = {}  # {type: {name: detail}}

    def _get_items(self, item_type: str) -> Dict[str, Dict]:
        """拉取指定 type 的物品数据并建 name->detail 映射（带缓存）。"""
        if item_type in self._cache:
            return self._cache[item_type]
        url = f"{self.base_url}/items"
        params = {"league": self.league, "type": item_type}
        data = self.client.get_json(url, params=params)
        mapping: Dict[str, Dict] = {}
        for entry in data.get("lines", []) or []:
            name = entry.get("name")
            if name:
                mapping[name] = entry
        self._cache[item_type] = mapping
        return mapping

    @staticmethod
    def _entry_to_price(entry: Dict) -> Optional[Dict]:
        """将 poe.ninja 的 entry 转换为统一价格结构。

        poe.ninja 物品返回 chaosValue（混沌石价）与 divineValue（神圣石价）。
        返回原始 chaos 与 divine 两值，由上层按 design.md 4.3 决定口径入库。
        """
        chaos = entry.get("chaosValue")
        divine = entry.get("divineValue")
        if chaos is None or divine is None:
            return None
        return {"chaos": float(chaos), "divine": float(divine)}

    def get_price(self, query_name_en: str, query_name_cn: str) -> Optional[Dict]:
        """按英文名轮询各 type 查找物品，返回 {chaos, divine} 或 None。"""
        if self.mock_enabled:
            if query_name_en in MOCK_PRICES:
                chaos, divine = MOCK_PRICES[query_name_en]
                return {"chaos": chaos, "divine": divine}
            return None
        for item_type in ITEM_TYPES:
            mapping = self._get_items(item_type)
            entry = mapping.get(query_name_en)
            if entry is not None:
                return self._entry_to_price(entry)
        return None

    def get_chaos_per_divine(self) -> float:
        """从 Currency 类型获取 Divine Orb 汇率（1 divine = ? chaos）。"""
        if self.mock_enabled:
            return MOCK_CHAOS_PER_DIVINE
        mapping = self._get_items("Currency")
        divine = mapping.get("Divine Orb")
        if divine is None:
            logger.warning("poe.ninja 未返回 Divine Orb 汇率")
            return 0.0
        return float(divine.get("chaosValue", 0.0))

    def batch_get_prices(self, items: List[Dict]) -> Dict[str, Dict]:
        """批量获取价格，key 为 query_name_en。"""
        result: Dict[str, Dict] = {}
        for item in items:
            qen = item.get("query_name_en")
            qcn = item.get("query_name_cn")
            if not qen:
                continue
            price = self.get_price(qen, qcn)
            if price is not None:
                result[qen] = price
        return result
