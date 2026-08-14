"""国际服价格抓取器（poe.ninja）。

从 poe.ninja 拉取物品价格与 Divine Orb 汇率。
设计文档 4.3：入库换算 - divine 原价→divine/chaos×汇率；chaos 原价→chaos/divine÷汇率。

2026 API 迁移说明（旧接口 /api/data/ItemOverview 已废弃返回 404）：
- 汇率：     GET /poe1/api/economy/exchange/current/overview?type=Currency
             返回 core.rates.divine（表示 1 chaos = ? divine），故 chaos_per_divine = 1/rates.divine
- 货币类：   GET /poe1/api/economy/stash/current/currency/overview
             返回 chaosEquivalent（仅混沌价，无 divine），支持 type=Currency/Fragment
- 仓库物品： GET /poe1/api/economy/stash/current/item/overview
             返回 chaosValue/divineValue，支持 type=UniqueWeapon/DivinationCard 等

匹配策略：纯精确匹配。query_name_en 必须与 poe.ninja 实际返回的 name 完全一致；
匹配不到即视为名称错误，返回 None（上层记为 not_found），并打 warning 日志提示
用户核对/修正名称。不做后缀剥离、不做模糊/退化匹配。
"""
from __future__ import annotations

from typing import Dict, List, Optional

from app.core.client import HttpClient
from app.core.config import settings
from app.core.log import get_logger
from app.scrapers.base import BasePriceScraper

logger = get_logger(__name__)

# 新 API 三类端点（相对 base_url）
CURRENCY_OVERVIEW = "/stash/current/currency/overview"
ITEM_OVERVIEW = "/stash/current/item/overview"
EXCHANGE_OVERVIEW = "/exchange/current/overview"

# 货币类 type：走 currency overview，仅返回混沌价（chaosEquivalent）
CURRENCY_TYPES = ["Currency", "Fragment"]

# 仓库物品类 type：走 item overview，返回 chaosValue/divineValue
# （个别 type 在某 league 可能返回 404/空，代码已做容错跳过）
STASH_ITEM_TYPES = [
    "UniqueWeapon", "UniqueArmour", "UniqueAccessory", "UniqueJewel",
    "UniqueFlask", "UniqueRelic", "SkillGem", "DivinationCard",
    "Map", "BaseType", "Invitation", "Memory", "Incubator",
]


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
        self._cache: Dict[str, Dict[str, Dict[str, float]]] = {}  # {type: {name: price}}

    def _fetch_lines(self, endpoint: str, item_type: str) -> List[Dict]:
        """请求指定端点并返回 lines；失败（404/网络错误）返回空列表。"""
        url = f"{self.base_url}{endpoint}"
        try:
            data = self.client.get_json(url, params={"league": self.league, "type": item_type})
        except Exception as exc:  # noqa: BLE001
            logger.warning("poe.ninja 请求失败 endpoint=%s type=%s: %s", endpoint, item_type, exc)
            return []
        return data.get("lines", []) or []

    def _get_currency_items(self, item_type: str) -> Dict[str, Dict[str, float]]:
        """货币类：currency overview，name->{chaos}（仅混沌价，无 divine）。"""
        if item_type in self._cache:
            return self._cache[item_type]
        mapping: Dict[str, Dict[str, float]] = {}
        for entry in self._fetch_lines(CURRENCY_OVERVIEW, item_type):
            name = entry.get("currencyTypeName")
            chaos = entry.get("chaosEquivalent")
            if name and chaos is not None:
                mapping[name] = {"chaos": float(chaos)}
        self._cache[item_type] = mapping
        return mapping

    def _get_stash_items(self, item_type: str) -> Dict[str, Dict[str, float]]:
        """仓库物品类：item overview，name->{chaos, divine}。

        同一 name 存在多个变体（如技能宝石各等级）时，按出现顺序覆盖取最后一条，
        保证精确匹配 query_name_en 时有确定结果。
        """
        if item_type in self._cache:
            return self._cache[item_type]
        mapping: Dict[str, Dict[str, float]] = {}
        for entry in self._fetch_lines(ITEM_OVERVIEW, item_type):
            name = entry.get("name")
            if not name:
                continue
            chaos = entry.get("chaosValue")
            divine = entry.get("divineValue")
            if chaos is None and divine is None:
                continue
            price: Dict[str, float] = {}
            if chaos is not None:
                price["chaos"] = float(chaos)
            if divine is not None:
                price["divine"] = float(divine)
            mapping[name] = price
        self._cache[item_type] = mapping
        return mapping

    def get_price(self, query_name_en: str, query_name_cn: str, item_type: str | None = None) -> Optional[Dict]:
        """按英文名精确匹配查找物品，返回 {chaos, divine} 或 None。

        传 item_type 时（策略已标注物品类型）只请求对应的单一 type 接口，
        把单物品查询从"轮询全部类型"降到 1 次请求；未标注则回退全类型轮询。
        匹配不到即名称错误，返回 None 并打日志提示用户修正。
        """
        if self.mock_enabled:
            if query_name_en in MOCK_PRICES:
                chaos, divine = MOCK_PRICES[query_name_en]
                return {"chaos": chaos, "divine": divine}
            logger.warning("mock 模式未找到物品: %s", query_name_en)
            return None

        if item_type:
            # 已标注类型：仅查询对应 type，避免轮询全部类型
            if item_type in CURRENCY_TYPES:
                entry = self._get_currency_items(item_type).get(query_name_en)
            else:
                entry = self._get_stash_items(item_type).get(query_name_en)
            if entry is not None:
                return entry
        else:
            for it in CURRENCY_TYPES:
                entry = self._get_currency_items(it).get(query_name_en)
                if entry is not None:
                    return entry
            for it in STASH_ITEM_TYPES:
                entry = self._get_stash_items(it).get(query_name_en)
                if entry is not None:
                    return entry

        logger.warning(
            "poe.ninja 未找到物品 [%s]%s，请核对 query_name_en / item_type 是否正确",
            query_name_en,
            f"（type={item_type}）" if item_type else "",
        )
        return None

    def get_chaos_per_divine(self) -> float:
        """从 exchange overview 获取 Divine Orb 汇率（1 divine = ? chaos）。

        exchange 返回 core.rates.divine = 1 chaos 对应的 divine 数，
        故 chaos_per_divine = 1 / rates.divine。
        """
        if self.mock_enabled:
            return MOCK_CHAOS_PER_DIVINE
        url = f"{self.base_url}{EXCHANGE_OVERVIEW}"
        try:
            data = self.client.get_json(url, params={"league": self.league, "type": "Currency"})
        except Exception as exc:  # noqa: BLE001
            logger.error("poe.ninja 汇率请求失败: %s", exc)
            return 0.0
        core = data.get("core") or {}
        rates = core.get("rates") or {}
        divine_rate = rates.get("divine")
        if divine_rate is None or float(divine_rate) <= 0:
            logger.warning("poe.ninja 未返回 Divine Orb 汇率（rates=%s）", rates)
            return 0.0
        return 1.0 / float(divine_rate)

    def batch_get_prices(self, items: List[Dict]) -> Dict[str, Dict]:
        """批量获取价格，key 为 query_name_en。

        每个物品若带 item_type 则只请求对应 type，减少请求次数。
        """
        result: Dict[str, Dict] = {}
        for item in items:
            qen = item.get("query_name_en")
            qcn = item.get("query_name_cn")
            if not qen:
                continue
            price = self.get_price(qen, qcn, item.get("item_type"))
            if price is not None:
                result[qen] = price
        return result
