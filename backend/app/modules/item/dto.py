"""物品库模块 DTO。"""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class ItemCreateReq(BaseModel):
    """新增物品请求。"""

    name_en: str = Field(description="英文物品名（poe.ninja 精确匹配 key）")
    name_cn: str | None = Field(default=None, description="中文物品名（页面展示）")
    item_type_en: str | None = Field(default=None, description="物品类型英文，如 SkillGem/Fragment")
    item_type_cn: str | None = Field(default=None, description="物品类型中文，如 技能宝石/碎片")
    category: str | None = Field(default=None, description="currency / item（不填则由 item_type_en 推导）")
    base_type: str | None = Field(default=None, description="基底类型")
    variant: str | None = Field(default=None, description="变体标识（多变体传奇）")
    gem_level: int | None = Field(default=None, description="宝石等级")
    gem_quality: int | None = Field(default=None, description="宝石品质")
    corrupted: bool | None = Field(default=None, description="是否腐化")
    icon_url: str | None = Field(default=None, description="图标 URL")
    details_id: str | None = Field(default=None, description="poe.ninja 详情页 slug")


class ItemUpdateReq(BaseModel):
    """更新物品请求（所有字段可选，仅更新传入的非空字段）。"""

    name_en: str | None = Field(default=None, description="英文物品名")
    name_cn: str | None = Field(default=None, description="中文物品名")
    item_type_en: str | None = Field(default=None, description="物品类型英文")
    item_type_cn: str | None = Field(default=None, description="物品类型中文")
    category: str | None = Field(default=None, description="currency / item")
    base_type: str | None = Field(default=None, description="基底类型")
    variant: str | None = Field(default=None, description="变体标识")
    gem_level: int | None = Field(default=None, description="宝石等级")
    gem_quality: int | None = Field(default=None, description="宝石品质")
    corrupted: bool | None = Field(default=None, description="是否腐化")
    icon_url: str | None = Field(default=None, description="图标 URL")
    details_id: str | None = Field(default=None, description="poe.ninja 详情页 slug")


class ItemDropSourceRsp(BaseModel):
    """物品掉落来源响应（详情页抽屉展示）。"""

    drop_source: str = Field(description="掉落来源类型：boss/world/map/craft")
    boss_name: str | None = Field(default=None, description="boss 名称（drop_source=boss 时）")
    drop_rate: float | None = Field(default=None, description="掉率，仅 boss 来源有值；空=未知")


class ItemTypeOptionRsp(BaseModel):
    """物品类型选项响应（内置完整 PoE 1 类型表，用于编辑表单下拉选择）。"""

    item_type_en: str = Field(description="类型英文（poe.ninja type）")
    item_type_cn: str = Field(description="类型中文")
    category: str = Field(description="currency / item")
    label: str = Field(description="展示文案，如「SkillGem / 技能宝石」")


class ItemTypeNodeRsp(BaseModel):
    """类型侧栏节点（Ninja 风格左侧分类树用）。"""

    item_type_en: str = Field(description="类型英文（poe.ninja type）")
    item_type_cn: str = Field(description="类型中文")
    category: str = Field(description="currency / item")
    icon: str = Field(description="emoji 图标（兜底展示）")


class ItemTypeGroupRsp(BaseModel):
    """类型侧栏分组（对应 Ninja GENERAL/EQUIPMENT & GEMS/ATLAS/CRAFTING 4 大组）。"""

    group: str = Field(description="组名，如 GENERAL")
    types: list[ItemTypeNodeRsp] = Field(description="组内类型节点（按 Ninja 侧栏顺序）")


class ItemRsp(BaseModel):
    """物品响应。"""

    item_uuid: str
    name_en: str
    name_cn: str | None = None
    item_type_en: str | None = None
    item_type_cn: str | None = None
    category: str | None = None
    base_type: str | None = None
    variant: str | None = None
    gem_level: int | None = None
    gem_quality: int | None = None
    corrupted: bool | None = None
    icon_url: str | None = None
    details_id: str | None = None
    last_sync_time_en: datetime | None = Field(default=None, description="国际服(en)最近成功同步时间")
    last_sync_time_cn: datetime | None = Field(default=None, description="国服(cn)最近成功同步时间")
    price_chaos_en: float | None = Field(default=None, description="国际服(en)最新混沌石价格")
    price_divine_en: float | None = Field(default=None, description="国际服(en)最新神圣石价格")
    price_chaos_cn: float | None = Field(default=None, description="国服(cn)最新混沌石价格")
    price_divine_cn: float | None = Field(default=None, description="国服(cn)最新神圣石价格")
    drop_rate: float | None = Field(default=None, description="物品掉率（仅 boss 来源掉率的平均值，无则 None）")
    drop_rates: list[float] = Field(default_factory=list, description="boss 来源的去重掉率列表")
    drop_sources: list[ItemDropSourceRsp] = Field(default_factory=list, description="掉落来源明细")
    check_status_en: str | None = Field(default=None, description="国际服(en)检测状态：pass/fail/none")
    check_status_cn: str | None = Field(default=None, description="国服(cn)检测状态：pass/fail/none")
    check_time_en: datetime | None = Field(default=None, description="国际服(en)最近检测时间")
    check_time_cn: datetime | None = Field(default=None, description="国服(cn)最近检测时间")
    updated_at: datetime | None = None


class ItemListReq(BaseModel):
    """物品列表查询请求。"""

    page: int = Field(default=1, ge=1, description="页码")
    page_size: int = Field(default=20, ge=1, le=100, description="每页数量")
    name_cn: str | None = Field(default=None, description="中文名模糊查询")
    name_en: str | None = Field(default=None, description="英文名模糊查询")
    item_type_en: str | None = Field(default=None, description="类型筛选")
    check_status: str | None = Field(default=None, description="检测状态筛选：pass/fail/none")


class ItemListRsp(BaseModel):
    """物品列表分页响应。"""

    total: int = Field(description="总数")
    page: int = Field(description="当前页码")
    page_size: int = Field(description="每页数量")
    items: list[ItemRsp] = Field(default_factory=list, description="物品列表")


class ItemTypeStatsRsp(BaseModel):
    """物品类型统计响应。"""

    item_type_en: str = Field(description="类型英文")
    count: int = Field(description="数量")
