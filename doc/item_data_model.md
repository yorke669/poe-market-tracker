# 物品数据模型整体复盘（基于 GGG / poe.ninja 官方接口）

> 目标：根据 GGG 官方接口文档与 poe.ninja 官方 API，整体梳理「物品」应该有哪些数据，
> 如何组织数据模型，以便于策略收益计算、价格追踪、名称校验等场景的查询。
> 本文档是复盘结论，落地改造以本文档为准。

---

## 1. 数据源定位：为什么用 poe.ninja 而非 GGG 官方 API

**GGG 官方 API**（`pathofexile.com/developer/docs`）：
- 提供只读数据快照，需 **OAuth 2.1** 授权
- **新应用注册已暂停**（"currently unable to process new applications"）
- 主文档未直接列出 trade / stash / 物品数据结构端点
- 定位是官方交易站数据，**不直接给出 chaos/divine 定价**

**poe.ninja 官方 API**（`poe.ninja/docs/api`，唯一公开支持的经济类接口）：
- 聚合官方 trade 数据，**直接给出 chaos/divine 估值**，正是收益计算所需
- 公开支持 economy 接口，5 分钟缓存（ETag），PoE1 每 15 分钟刷新
- 需设置描述性 User-Agent

**结论**：价格数据源用 **poe.ninja**；GGG 官方 API 不适用（注册暂停 + 无定价）。GGG 的 trade 数据可由 poe.ninja 间接代表。

---

## 2. poe.ninja 完整物品分类（PoE 1）

两类接口，数据结构不同，必须区分：

### 2.1 货币/兑换类（走 `stash/current/currency/overview`，仅返回 `chaosEquivalent`）
| type | 说明 | type | 说明 |
|---|---|---|---|
| `Currency` | 通货 | `Oil` | 油 |
| `Fragment` | 碎片 | `DeliriumOrb` | 谵妄宝珠 |
| `Runegraft` | 符文雕刻 | `Scarab` | 圣甲虫 |
| `AllflameEmber` | 万焰余烬 | `Astrolabe` | 星盘 |
| `Tattoo` | 纹身 | `Fossil` | 化石 |
| `Omen` | 预兆 | `Resonator` | 共振器 |
| `DjinnCoin` | 神灯硬币 | `Essence` | 精髓 |
| `Ducat` | 杜卡特 | `DivinationCard` | 命运卡 |
| `EnshroudingCrystal` | 覆裹水晶 | `Artifact` | 遗物 |

> 注意：`DivinationCard` 在 PoE1 可能出现在 currency/overview 或 item/overview，需实测确认。

### 2.2 仓库物品类（走 `stash/current/item/overview`，返回 `chaosValue` + `divineValue` + 元数据）
| type | 说明 | type | 说明 |
|---|---|---|---|
| `Wombgift` | 子宫赠礼 | `ImbuedGem` | 灌注宝石 |
| `Incubator` | 孵化器 | `ClusterJewel` | 集群珠宝 |
| `UniqueWeapon` | 传奇武器 | `Map` | 地图 |
| `UniqueArmour` | 传奇护甲 | `BlightedMap` | 枯萎地图 |
| `UniqueAccessory` | 传奇饰品 | `BlightRavagedMap` | 枯萎蹂躏地图 |
| `UniqueFlask` | 传奇药剂 | `UniqueMap` | 传奇地图 |
| `UniqueJewel` | 传奇珠宝 | `ValdoMap` | 瓦尔多地图 |
| `ForbiddenJewel` | 禁忌珠宝 | `Invitation` | 邀请函 |
| `ShrineBelt` | 圣坛腰带 | `Memory` | 记忆 |
| `UniqueTincture` | 传奇酊剂 | `IncursionTemple` | 神庙 |
| `UniqueRelic` | 传奇圣物 | `BaseType` | 基底类型 |
| `SkillGem` | 技能宝石 | `Flask` | 药剂 |
| `Beast` | 野兽 | `Vial` | 小瓶 |

---

## 3. 两类接口的数据结构差异（决定数据模型）

### 3.1 货币类 `currency/overview` 行结构
| 字段 | 类型 | 说明 |
|---|---|---|
| `currencyTypeName` | string | 通货名称（匹配 key） |
| `detailsId` | string | 详情页 slug |
| `chaosEquivalent` | number | **混沌估值（唯一定价）** |
| `pay` / `receive` | object | 兑换侧数据 |
| `paySparkLine` / `receiveSparkLine` | array | 价格趋势 |

> **关键**：货币类**没有 divine 原价**，只有 `chaosEquivalent`。入库需用 `divine = chaos ÷ 汇率` 换算。

### 3.2 物品类 `item/overview` 行结构
| 字段 | 类型 | 说明 | 是否入物品库 |
|---|---|---|---|
| `id` | number | 行 id | 否 |
| `name` | string | 物品名（匹配 key） | **是** |
| `baseType` | string | 基底类型 | 是 |
| `itemType` | string | 装备类别（Amulet/Body Armour…） | 是 |
| `itemClass` | number | 稀有度（3=传奇等） | 可选 |
| `detailsId` | string | 详情页 slug | 是 |
| `chaosValue` | number | 混沌估值 | 价格表 |
| `divineValue` | number | 神圣估值 | 价格表 |
| `exaltedValue` | number | 崇高估值（0 时省略） | 可选 |
| `variant` | string | 变体标识（多变体传奇） | **是** |
| `corrupted` | boolean | 是否腐化 | 是 |
| `links` | number | 链接孔数 | 可选 |
| `gemLevel` | number | 宝石等级 | **是** |
| `gemQuality` | number | 宝石品质 | 可选 |
| `levelRequired` | number | 需求等级 | 可选 |
| `stackSize` | number | 最大堆叠 | 可选 |
| `mapTier` | number | 地图阶数 | 可选 |
| `implicitModifiers` / `explicitModifiers` / `mutatedModifiers` | array | 词缀 | 可选 |
| `flavourText` | string | 风味文本 | 否 |
| `count` | number | 支撑价格观测次数 | 可选 |
| `listingCount` | number | 当前挂牌数 | 可选 |
| `icon` | string | 物品图标 URL | **是** |
| `sparkLine` | array | 近期价格趋势 | 价格表 |

> **关键**：物品类有 `chaosValue` + `divineValue` 双定价。且**同名物品可有多个变体**（不同 `variant` / `gemLevel` / `corrupted`），价格不同。

---

## 4. 物品数据模型设计（建议）

核心思路：**拆成「物品库 items」+「boss 库 bosses」+「价格 price_history」+「掉率 item_drop」**，
把物品静态属性、boss、掉率来源、动态价格解耦。当前 `strategy_items` 直接挂策略、无独立物品库/boss 库的问题需要重构。

### 4.1 物品库表 `items`（新增，静态属性）
| 字段 | 类型 | 说明 |
|---|---|---|
| id | SERIAL PK | 内部主键（仅供内部引用） |
| item_uuid | CHAR(36) UNIQUE | **对外稳定业务标识**（UUID，跨系统/导入导出稳定） |
| name_en | VARCHAR(200) UNIQUE | **英文物品名**（国际服 poe.ninja 精确匹配 key） |
| name_cn | VARCHAR(200) | **中文物品名**（国服查询 key + 页面展示） |
| item_type | VARCHAR(50) | **所属 type**（SkillGem/Fragment/…，决定查哪个接口） |
| category | VARCHAR(20) | 接口类别：`currency` / `item`（由 item_type 推导） |
| base_type | VARCHAR(200) | 基底类型 |
| variant | VARCHAR(100) | 变体标识（多变体传奇） |
| gem_level | INT | 宝石等级（SkillGem） |
| gem_quality | INT | 宝石品质 |
| corrupted | BOOLEAN | 是否腐化 |
| icon_url | VARCHAR(500) | 图标 URL |
| details_id | VARCHAR(100) | poe.ninja 详情页 slug |
| updated_at | TIMESTAMP | 元数据更新时间 |

**设计要点**：
- **对外关联统一用 `item_uuid`**（不是裸 `id`）：`price_history`、`strategy_items`、`item_drops` 均以 `item_uuid` 关联物品，保证跨环境/导入导出稳定、不被数据库自增序号影响
- `id` 仅作内部物理主键，不对外暴露、不用于业务关联
- **双语字段**：`name_en`（国际服查询）+ `name_cn`（国服查询/展示），页面显示中文
- `name_en + variant + gem_level + corrupted` 组合决定一个**可区分定价的"定价单元"**
- 一个物品名可能有多条记录（不同 variant/gemLevel 价格不同）
- `item_type` → 唯一确定走哪个接口（currency 或 item）

### 4.2 Boss 表 `bosses`（新增，**每条记录 = 一个具体难度的 boss**，不从 YAML 加载）
| 字段 | 类型 | 说明 |
|---|---|---|
| id | SERIAL PK | 内部主键（仅供内部引用） |
| boss_uuid | CHAR(36) UNIQUE | **对外稳定业务标识**（UUID） |
| name | VARCHAR(100) UNIQUE | **boss 名称（含具体难度，如 "贤主 84" / "贤主 85"）** |
| name_en | VARCHAR(100) | boss 英文名（可选） |
| zone | VARCHAR(100) | 所在区域/地图 |
| description | TEXT | 描述/机制 |
| icon_url | VARCHAR(500) | 图标 URL |
| source_url | VARCHAR(500) | 掉落表来源（如 poewiki 链接） |
| created_at / updated_at | TIMESTAMP | 时间戳 |

**设计要点**：
- **boss 的粒度 = 具体难度**：贤主 84、贤主 85 是**两条独立 boss 记录**，各自有独立的掉落表，不设 `tier` 字段（难度已体现在独立记录中）
- **对外关联统一用 `boss_uuid`**（不是裸 `id`）：`item_drops` 用 `boss_uuid` 关联 boss
- **数据来源：逐个往数据库录入**（通过管理接口 `POST /api/bosses` 手动添加，不做批量 seed），后续可加"从 wiki 抓取"扩展
- **不依赖 YAML**（YAML 只描述策略，不承载 boss 主数据）
- **不设 `drop_level`**：物品基底等级(iLvl)属于掉落记录的属性，放 `item_drops.drop_item_level`

### 4.3 掉率来源表 `item_drops`（新增，记录物品从哪掉、掉率，**支持多路径**）
| 字段 | 类型 | 说明 |
|---|---|---|
| id | SERIAL PK | 主键 |
| item_uuid | CHAR(36) FK → items.item_uuid | **物品（对外稳定标识）** |
| drop_source | VARCHAR(20) | 来源类型：`boss` / `world` / `map` / `craft` |
| boss_uuid | CHAR(36) FK → bosses.boss_uuid | 当来源是 boss 时关联（关联到具体难度的 boss 记录） |
| drop_rate | FLOAT | **掉率（百分比，如 0.32%）** |
| drop_rate_confidence | VARCHAR(20) | 掉率置信度：exact/estimate/unknown |
| drop_item_level | INT | 掉落物品基底等级（iLvl，可选） |
| note | VARCHAR(200) | 备注（来源链接等） |
| updated_at | TIMESTAMP | 更新时间 |

**设计要点（多路径掉落）**：
- **一个物品可有多种掉落路径**：如"贤主 84 掉"、"贤主 85 也掉"，各自独立一条 item_drops 记录，掉率分别记录
- 也可能**只有其中一个 boss 掉**：只建该 boss 的 item_drops 记录即可
- `drop_source=boss` 时关联 `boss_uuid`（指向具体难度的 boss）；`world` 时无 boss_uuid
- `drop_rate` 为空 = 掉落但掉率未知（有值则收益计算用「掉率 × 价格」）

### 4.4 价格历史表 `price_history`（复用现有，扩展主键维度）
| 字段 | 类型 | 说明 |
|---|---|---|
| item_uuid | CHAR(36) FK → items.item_uuid | **关联物品库**（对外稳定标识） |
| server | VARCHAR(20) | en / cn |
| league | VARCHAR(50) | 赛季 |
| price_chaos / price_divine | FLOAT | 双口径定价 |
| chaos_per_divine | FLOAT | 汇率快照 |
| recorded_at | TIMESTAMP | 记录时间 |

**设计要点**：
- 用 `item_uuid` 关联，解决同名物品多变体的价格归属
- 货币类只有 chaos 原价，divine 由 `chaos ÷ 汇率` 入库时算好（保持双字段恒有值）
- **server 区分**：国际服 en（英文名查 poe.ninja）/ 国服 cn（中文名查国服数据源，预留）

### 4.5 策略物品表 `strategy_items`（改造，关联物品库）
| 字段 | 类型 | 说明 |
|---|---|---|
| strategy_id | INT FK | 策略 |
| item_uuid | CHAR(36) FK → items.item_uuid | **关联物品库**（对外稳定标识） |
| quantity / quantity_is_percent | FLOAT / BOOL | 数量或掉率（策略内约定的用量/掉率权重） |
| is_input | BOOL | 成本/收入 |

**设计要点**：去掉重复的 `query_name_en/cn/icon/type`（全部由 items 提供），只保留策略相关的 `quantity` / `is_input`。

---

## 5. 完整 type 常量（scraper 需补全）

当前 scraper 的 `CURRENCY_TYPES` / `STASH_ITEM_TYPES` 不完整，需补全为：

```python
# 货币类（currency/overview，仅 chaosEquivalent）
CURRENCY_TYPES = [
    "Currency", "Fragment", "Runegraft", "AllflameEmber", "Tattoo", "Omen",
    "DjinnCoin", "Ducat", "EnshroudingCrystal", "DivinationCard", "Artifact",
    "Oil", "DeliriumOrb", "Scarab", "Astrolabe", "Fossil", "Resonator", "Essence",
]

# 仓库物品类（item/overview，chaosValue + divineValue）
STASH_ITEM_TYPES = [
    "Wombgift", "Incubator", "UniqueWeapon", "UniqueArmour", "UniqueAccessory",
    "UniqueFlask", "UniqueJewel", "ForbiddenJewel", "ShrineBelt", "UniqueTincture",
    "UniqueRelic", "SkillGem", "ImbuedGem", "ClusterJewel", "Map", "BlightedMap",
    "BlightRavagedMap", "UniqueMap", "ValdoMap", "Invitation", "Memory",
    "IncursionTemple", "BaseType", "Flask", "Beast", "Vial",
]
```

`item_type → category` 映射：`item_type in CURRENCY_TYPES` → `currency`；否则 → `item`。

---

## 5.5 双语查询设计（页面中文 / 分服查询）

- **页面展示统一中文**：前端展示 `items.name_cn`，英文名仅作查询/调试辅助
- **国际服（en）**：用 `name_en` 精确匹配 poe.ninja 接口
- **国服（cn）——留口子，后面再调试**：接口层预留 `server=cn` 分支与数据源抽象（scraper 工厂），当前返回"国服数据源未接入"，待后续确定国服数据源再实现
- `GET /api/prices/{name}` 支持 `?server=en|cn`：按 server 选择查询 key（en→name_en / cn→name_cn）与对应数据源 scraper

---

## 6. 查询场景与索引设计

| 场景 | 查询方式 | 关键索引 |
|---|---|---|
| 策略收益计算 | strategy_items → items → price_history(最新) | price_history (item_uuid, server, recorded_at) |
| 物品掉率展示 | item_drops → items / bosses | item_drops (item_uuid) |
| Boss 掉率表 | bosses → item_drops → items | item_drops (boss_uuid) |
| 名称校验 check | items.item_type → 请求对应 type 接口 | items (name_en) |
| 价格追踪 | price_history by item_uuid | price_history (item_uuid, server, recorded_at) |
| 汇率 | divine_rates | divine_rates (server, league, recorded_at) |
| 中文检索 | items.name_cn LIKE | items (name_cn) |
| 英文检索 | items.name_en LIKE | items (name_en) |

---

## 7. 落地改造清单

1. **新增 `items` 表**（双语 name_en/name_cn + item_type/category + 变体元数据）+ model + dao
2. **新增 `bosses` 表**（含 `boss_uuid`）+ 独立 CRUD 管理接口（`GET/POST/PUT/DELETE /api/bosses`），**数据逐个手动录入，不从 YAML 加载**
3. **新增 `item_drops` 表**：记录物品掉率来源（boss/world，支持多路径）与掉率，关联 `item_uuid` / `boss_uuid`
4. **改造 `strategy_items`**：去掉物品冗余字段，加 `item_uuid` FK（关联 items.item_uuid）
5. **改造 `price_history`**：加 `item_uuid` FK（替代 item_name_en 为匹配键）
6. **scraper 补全 type 常量**，抓取时写入 items 元数据（icon/variant/gemLevel/corrupted）
7. **名称校验 check**：优先按 item_type 精准查，抓回元数据可自动补全 items
8. **双语查询**：`GET /api/prices/{name}` 支持 `server=en|cn`；en 用 name_en 查 poe.ninja，**cn 留口子（scraper 工厂预留，返回"未接入"）**；页面展示 name_cn
9. **策略 YAML**：物品配置增加 `item_type`（已加）；掉率引用 item_drops 而非重复在 YAML 维护
10. **前端**：物品库展示中文名、type、图标、变体；新增 Boss 库管理页；校验页已显示类型

---

## 8. 注意事项
- GGG 官方 API 新应用注册暂停，不建议作为数据源
- poe.ninja API 无版本控制无 SLA，破坏性变更随时可能，需抽象抓取器 + 缓存容错
- 货币类 vs 物品类字段不同：货币类仅 chaosEquivalent，物品类有 chaosValue+divineValue
- 同名多变体（variant/gemLevel/corrupted）是价格区分的关键，必须建模
