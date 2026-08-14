# 查询国际服价格技术方案（poe.ninja）

> 本文档总结 POE 项目如何从 poe.ninja 查询国际服(en)物品价格与汇率，覆盖
> API 端点、抓取器实现、名称匹配策略、日志、以及管理后台名称校验功能。
> 适用于 PoE 1，league 以 `Allflame` 为例。

---

## 1. API 概览（2026 迁移后）

poe.ninja 旧接口 `/api/data/ItemOverview` 已废弃（返回 404），迁移到新路径，
基地址为 `https://poe.ninja/poe1/api/economy`。三类端点：

| 用途 | 端点 | 关键字段 |
|---|---|---|
| 汇率 | `/exchange/current/overview?type=Currency` | `core.rates.divine` |
| 货币类价格 | `/stash/current/currency/overview` | `chaosEquivalent`（仅混沌价） |
| 仓库物品价格 | `/stash/current/item/overview` | `chaosValue` / `divineValue` |

### 1.1 汇率（1 divine = ? chaos）

```
GET /poe1/api/economy/exchange/current/overview?league=Allflame&type=Currency
```

返回 `core.rates.divine`，它表示「1 chaos = ? divine」（即 chaos_per_divine 的倒数）：

```
chaos_per_divine = 1 / rates.divine
```

实测 `Allflame` league 返回 `rates.divine = 0.005160`，即 `chaos_per_divine = 193.8`。

### 1.2 货币类（Currency / Fragment）

```
GET /poe1/api/economy/stash/current/currency/overview?league=Allflame&type=Fragment
```

返回 `lines[].currencyTypeName` + `chaosEquivalent`。
**仅提供混沌价，无 divine 原价**，入库时由 `convert_to_dual` 用 `chaos ÷ 汇率` 换算 divine 价。

### 1.3 仓库物品类（Unique / SkillGem / Map 等）

```
GET /poe1/api/economy/stash/current/item/overview?league=Allflame&type=SkillGem
```

返回 `lines[].name` + `chaosValue` / `divineValue`（两条都有）。
个别 type 在某 league 可能返回 404 / 空（如 Allflame 的 `DivinationCard`），已做容错跳过。

### 1.4 league 参数大小写敏感

`league` 参数**大小写敏感**：小写 `allflame` 返回空数据，须用 `Allflame`。
当前 `default_league` 配置为 `Allflame`。

---

## 2. 抓取器实现（backend/app/scrapers/poe_ninja.py）

`PoeNinjaScraper` 实现 `BasePriceScraper` 抽象基类，对外暴露：

- `get_price(query_name_en, query_name_cn) -> {chaos, divine} | None`
- `get_chaos_per_divine() -> float`
- `batch_get_prices(items) -> {query_name_en: {chaos, divine}}`

### 2.1 类型分组

```python
CURRENCY_TYPES = ["Currency", "Fragment"]                  # 走 currency overview
STASH_ITEM_TYPES = ["UniqueWeapon", "UniqueArmour", ...]   # 走 item overview
```

先查货币类（仅混沌价），再查仓库物品类（混沌+神圣价）。同一 `name` 存在多个
变体（如技能宝石各等级）时，按出现顺序覆盖取最后一条，保证精确匹配有确定结果。

### 2.2 mock 降级

`settings.scraper.mock_enabled` 控制是否用内置 `MOCK_PRICES` + `MOCK_CHAOS_PER_DIVINE`
（默认 `false`，走真实在线价格；仅无外网测试环境用 `APP_SCRAPER__MOCK_ENABLED=true` 临时开启）。

### 2.3 item_type 精准查询（优化请求数）

poe.ninja 的分类 API 按 type 分端点（UniqueWeapon 一个文件、SkillGem 一个文件…），
无"按名称搜索"接口。若不做处理，查一个物品需**按类型顺序轮询全部 type**，
直到命中（如技能宝石在类型列表最后，查一个要发 9 次请求）。

优化方案：**给策略物品标注 `item_type`**，查询时只请求对应 type：

- 策略配置/数据库 `strategy_items.item_type` 字段（如 `SkillGem`、`Fragment`）
- `scraper.get_price(query_name_en, query_name_cn, item_type)`：传 item_type 时
  只请求该 type 接口；未标注则回退全类型轮询（向后兼容）
- 请求优化效果：单物品从轮询 9 个 type 降到 **1 次请求**；批量 refresh 因
  实例级缓存去重，每个 type 只拉一次

校验/刷新流程均传递 item_type：
- `price/service.py check_items` → `scraper.get_price(..., item.item_type)`
- `price/biz.py refresh` → `scraper.get_price(qen, qcn, item.get("item_type"))`
- 前端 `AdminCheck.vue` 加载时保存 `item_type`，check 请求带上，表格展示类型列

数据库迁移：`scripts/init_db.py` 已加 `_migrate()`，对已存在的
`strategy_items` 表 `ALTER TABLE ADD COLUMN item_type`（create_all 不会加列）。

---

## 3. 名称匹配策略（纯精确匹配）

> **原则：不做后缀剥离、不做模糊/退化匹配。** 匹配不到即视为名称错误。

- `query_name_en` 必须与 poe.ninja 实际返回的 `name` **完全一致**。
- 新 API 的 SkillGem 返回名称**不带 `(Lvl N)` 后缀**（等级拆到 `gemLevel` 字段），
  因此策略配置里 `"Awakened Empower Support (Lvl 1)"` 这类带后缀的名称**查不到**。
- 匹配不到返回 `None`，上层记为 `not_found`，并打 warning 日志：
  > `poe.ninja 未找到物品 [xxx]，请核对 query_name_en 是否为 poe.ninja 实际返回的英文名`
- 由用户在管理界面修正 `query_name_en`（去掉后缀）后重新查询，改对为止。

---

## 4. HTTP 请求日志（backend/app/core/client.py）

`HttpClient.get_json` 对每次请求记录 REQ/RESP 日志到 `logs/app.log`（控制台+文件，按天滚动）：

```
HTTP REQ  | attempt=1 | GET https://poe.ninja/.../leagues | headers={...} | body=
HTTP RESP | status=200 | elapsed_ms=734.2 | url=https://... | headers={...} | body=[...]
```

- **REQ**：attempt（重试次数）、method、完整 URL（含 query 参数）、请求头、body 摘要
- **RESP**：status、耗时（elapsed_ms）、URL、响应头、body 摘要
- **body 截断**：超 500 字符截断（`_BODY_MAX_CHARS`），避免大响应刷爆日志
- **敏感头脱敏**：`authorization` / `cookie` / `x-api-key` 等显示为 `***`
- **4xx 不重试**：确定性失败（如 404）直接抛出；仅超时/网络错误重试（`_RETRYABLE`）

---

## 5. 管理后台 · 物品名称校验

新增后端接口 + 前端管理页，用于逐个校验 `query_name_en` 能否从 poe.ninja 查到价格。

### 5.1 后端接口

```
POST /api/prices/check
{
  "server": "en",
  "items": [{ "item_name_en": "Reality Fragment", "item_name_cn": "现实碎片" }]
}
```

返回：
```json
{
  "code": 0,
  "data": {
    "server": "en", "league": "Allflame",
    "total": 5, "found": 3, "not_found": 2,
    "items": [
      { "item_name_en": "Reality Fragment", "item_name_cn": null, "found": true, "chaos": 5.0, "divine": null },
      { "item_name_en": "xxx", "item_name_cn": null, "found": false, "chaos": null, "divine": null }
    ]
  }
}
```

分层实现（遵循 Controller→Biz→Service 规范）：
- `dto.py`：`PriceCheckReq` / `PriceCheckItemReq` / `PriceCheckRsp` / `PriceCheckItemRsp`
- `service.py`：`check_items(scraper, items)` 逐个实时查询（不入库）
- `biz.py`：`check(req)` 校验 server、创建 scraper、调 service
- `controller.py`：`POST /check` 路由

### 5.2 前端管理页（frontend/index.html）

- 导航新增「管理后台」入口，点击进入物品校验视图
- 点击「加载全部物品」→ `GET /api/strategies` 展平所有策略物品
- 每行显示：中文名、所属策略、可编辑的 `query_name_en` 输入框、校验结果、查询按钮
- 点击「查询」→ `POST /api/prices/check`，命中显示「✓ 命中 + 价格」，未命中显示「✗ 未找到」
- 未命中的物品，可在输入框直接修改 `query_name_en` 后重新查询（改对为止）

### 5.3 CORS

后端 `main.py` 已加 `CORSMiddleware`（`allow_origins=["*"]`），允许前端静态页跨域访问。

---

## 6. 关键配置

| 配置项 | 位置 | 值 |
|---|---|---|
| poe.ninja base_url | `config/settings.yaml` `poe_ninja.base_url` | `https://poe.ninja/poe1/api/economy` |
| 默认 league | `config/settings.yaml` `scraper.default_league` | `Allflame` |
| mock 开关 | `config/settings.yaml` `scraper.mock_enabled` | `false`（生产在线） |
| 抓取超时/重试 | `config/settings.yaml` `poe_ninja.timeout_seconds/retry_times` | `15` / `2` |

---

## 7. 已知限制 / 待优化

- **技能宝石变体**：新 API 返回名称不带 `(Lvl N)`，需用户改名为不带后缀的名称；
  若需精确到等级，后续可扩展利用 `gemLevel` / `variant` 字段（当前未启用）。
- **iLvl 变体**：item overview 不区分物品等级，`(iLvl N)` 后缀无法精确匹配。
- **前端未接真实数据**：`index.html` 的策略列表/详情仍为演示数据，仅管理校验页接了后端。
- **鉴权**：管理接口尚未接入认证。
