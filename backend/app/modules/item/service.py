"""物品库模块服务层（核心业务逻辑）。

负责物品库的增删改查与 item_type → category 推导。
不直接操作 HTTP 请求对象。
"""
from __future__ import annotations

from app.core.exception import BusinessException
from app.core.models import Item
from app.modules.item.constants import ITEM_TYPE_GROUPS, ITEM_TYPE_OPTIONS, get_type_icon
from app.modules.item.dao import ItemDao
from app.modules.item.dto import (
    ItemCreateReq, ItemListReq, ItemListRsp, ItemRsp, ItemTypeGroupRsp, ItemTypeNodeRsp,
    ItemTypeOptionRsp, ItemTypeStatsRsp, ItemUpdateReq,
)

# 货币类 type → category=currency；其余 → item
_CURRENCY_TYPES = {
    "Currency", "Fragment", "Runegraft", "AllflameEmber", "Tattoo", "Omen",
    "DjinnCoin", "Ducat", "EnshroudingCrystal", "DivinationCard", "Artifact",
    "Oil", "DeliriumOrb", "Scarab", "Astrolabe", "Fossil", "Resonator", "Essence",
}


class ItemService:
    """物品库核心服务。"""

    @staticmethod
    def _derive_category(item_type_en: str | None) -> str | None:
        """由 item_type_en 推导 category（currency / item）。"""
        if not item_type_en:
            return None
        return "currency" if item_type_en in _CURRENCY_TYPES else "item"

    @staticmethod
    def _drop_info(session, item_uuid: str):
        """查询物品掉落信息。

        仅 drop_source='boss' 的记录才算掉率；返回：
        (平均掉率, 去重掉率列表, 掉落来源明细列表)。
        非 boss 来源掉率视为空（掉率未知）。
        """
        from app.modules.itemdrop.dao import ItemDropDao
        from app.modules.boss.dao import BossDao
        from app.modules.item.dto import ItemDropSourceRsp

        drops = ItemDropDao.list_by_item(session, item_uuid)

        # 掉率来源明细：仅 boss 来源带掉率，非 boss 来源掉率为空
        sources: list[ItemDropSourceRsp] = []
        for d in drops:
            boss_name = None
            if d.boss_uuid:
                boss = BossDao.get_by_uuid(session, d.boss_uuid)
                boss_name = boss.name if boss else None
            sources.append(ItemDropSourceRsp(
                drop_source=d.drop_source,
                boss_name=boss_name,
                drop_rate=d.drop_rate if d.drop_source == "boss" else None,
            ))

        # 平均掉率：仅统计 boss 来源的非空掉率
        rates = sorted({d.drop_rate for d in drops if d.drop_source == "boss" and d.drop_rate is not None})
        avg = round(sum(rates) / len(rates), 6) if rates else None
        return avg, rates, sources

    @staticmethod
    def _to_rsp(session, item: Item) -> ItemRsp:
        drop_rate, drop_rates, drop_sources = ItemService._drop_info(session, item.item_uuid)
        return ItemRsp(
            item_uuid=item.item_uuid,
            name_en=item.name_en,
            name_cn=item.name_cn,
            item_type_en=item.item_type_en,
            item_type_cn=item.item_type_cn,
            category=item.category,
            base_type=item.base_type,
            variant=item.variant,
            gem_level=item.gem_level,
            gem_quality=item.gem_quality,
            corrupted=item.corrupted,
            icon_url=item.icon_url,
            details_id=item.details_id,
            last_sync_time_en=item.last_sync_time_en,
            last_sync_time_cn=item.last_sync_time_cn,
            price_chaos_en=item.price_chaos_en,
            price_divine_en=item.price_divine_en,
            price_chaos_cn=item.price_chaos_cn,
            price_divine_cn=item.price_divine_cn,
            drop_rate=drop_rate,
            drop_rates=drop_rates,
            drop_sources=drop_sources,
            check_status_en=item.check_status_en,
            check_status_cn=item.check_status_cn,
            check_time_en=item.check_time_en,
            check_time_cn=item.check_time_cn,
            updated_at=item.updated_at,
        )

    @staticmethod
    def list_items(session, req: ItemListReq) -> ItemListRsp:
        """分页查询物品列表。"""
        # 查询总数
        total = ItemDao.count_items(
            session,
            name_cn=req.name_cn,
            name_en=req.name_en,
            item_type_en=req.item_type_en,
            check_status=req.check_status,
        )

        # 分页查询
        items = ItemDao.list_items(
            session,
            page=req.page,
            page_size=req.page_size,
            name_cn=req.name_cn,
            name_en=req.name_en,
            item_type_en=req.item_type_en,
            check_status=req.check_status,
        )

        # 转换为响应
        item_rsps = [ItemService._to_rsp(session, i) for i in items]

        return ItemListRsp(
            total=total,
            page=req.page,
            page_size=req.page_size,
            items=item_rsps,
        )

    @staticmethod
    def get_type_stats(session) -> list[ItemTypeStatsRsp]:
        """获取物品类型统计（所有数据）。"""
        return ItemDao.get_type_stats(session)

    def get_item(self, session, item_uuid: str) -> ItemRsp:
        item = ItemDao.get_by_uuid(session, item_uuid)
        if item is None:
            raise BusinessException(code=404, msg=f"物品不存在: {item_uuid}")
        return self._to_rsp(session, item)

    @staticmethod
    def list_type_options() -> list[ItemTypeOptionRsp]:
        """返回内置完整类型选项（PoE 1 全类型），用于编辑表单下拉自动带出中英文。"""
        return [
            ItemTypeOptionRsp(
                item_type_en=en,
                item_type_cn=cn,
                category=cat,
                label=f"{en} / {cn}",
            )
            for en, cn, cat in ITEM_TYPE_OPTIONS
        ]

    @staticmethod
    def list_type_groups() -> list[ItemTypeGroupRsp]:
        """返回类型侧栏分组（按 Ninja 顺序：GENERAL / EQUIPMENT & GEMS / ATLAS / CRAFTING）。"""
        # 按 item_type_en 索引，避免 O(N^2)
        opt_map = {en: (cn, cat) for en, cn, cat in ITEM_TYPE_OPTIONS}
        groups: list[ItemTypeGroupRsp] = []
        for group_name, type_keys in ITEM_TYPE_GROUPS:
            nodes: list[ItemTypeNodeRsp] = []
            for en in type_keys:
                cn, cat = opt_map.get(en, (en, ""))
                nodes.append(ItemTypeNodeRsp(
                    item_type_en=en, item_type_cn=cn, category=cat, icon=get_type_icon(en),
                ))
            groups.append(ItemTypeGroupRsp(group=group_name, types=nodes))
        return groups

    def create_item(self, session, req: ItemCreateReq) -> ItemRsp:
        if ItemDao.get_by_name_en(session, req.name_en):
            raise BusinessException(code=400, msg=f"物品已存在: {req.name_en}")
        category = req.category or self._derive_category(req.item_type_en)
        item = Item(
            name_en=req.name_en,
            name_cn=req.name_cn,
            item_type_en=req.item_type_en,
            item_type_cn=req.item_type_cn,
            category=category,
            base_type=req.base_type,
            variant=req.variant,
            gem_level=req.gem_level,
            gem_quality=req.gem_quality,
            corrupted=req.corrupted,
            icon_url=req.icon_url,
            details_id=req.details_id,
        )
        ItemDao.add(session, item)
        return self._to_rsp(session, item)

    def update_item(self, session, item_uuid: str, req: ItemUpdateReq) -> ItemRsp:
        item = ItemDao.get_by_uuid(session, item_uuid)
        if item is None:
            raise BusinessException(code=404, msg=f"物品不存在: {item_uuid}")
        # 仅更新非空字段
        data = req.model_dump(exclude_unset=True)
        if "name_en" in data and data["name_en"] != item.name_en:
            dup = ItemDao.get_by_name_en(session, data["name_en"])
            if dup and dup.item_uuid != item_uuid:
                raise BusinessException(code=400, msg=f"物品已存在: {data['name_en']}")
        for key, value in data.items():
            setattr(item, key, value)
        if "item_type_en" in data or "category" in data:
            if not item.category:
                item.category = self._derive_category(item.item_type_en)
        return self._to_rsp(session, item)

    def delete_item(self, session, item_uuid: str) -> bool:
        item = ItemDao.get_by_uuid(session, item_uuid)
        if item is None:
            raise BusinessException(code=404, msg=f"物品不存在: {item_uuid}")
        session.delete(item)
        return True
