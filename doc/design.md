# POE 策略收益分析系统 - 设计文档

## 1. 项目概述

### 1.1 目标
构建一个类似 PoeProMax 的 POE 游戏策略收益分析工具，支持：
- Boss/刷图/做装策略的成本收益计算
- 国际服/国服价格切换
- 7天价格走势可视化
- 策略管理（YAML 配置）

### 1.2 核心功能
| 功能 | 说明 |
|---|---|
| 策略展示 | 按类别展示策略列表，查看策略详情 |
| 收益计算 | 基于掉率 × 实时价格计算期望收益 |
| 价格追踪 | 定时抓取物品价格，记录7天走势 |
| 服务器切换 | 支持国际服/国服价格切换 |
| 管理后台 | 固定账号密码登录，管理策略配置 |

---

## 2. 技术栈

| 层级 | 技术选型 |
|---|---|
| 前端 | Vue 3 + TypeScript + Vite + Pinia + Chart.js |
| 后端 | Python 3.11+ + FastAPI + SQLAlchemy |
| 数据库 | PostgreSQL |
| 定时任务 | APScheduler |
| 包管理 | uv (后端) + npm (前端) |

---

## 3. 架构设计

```
┌─────────────────────────────────────────────────────────────┐
│                        前端 (Vue 3)                          │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐    │
│  │ 策略列表  │  │ 策略详情  │  │ 价格图表  │  │ 管理后台  │    │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘    │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                     后端 API (FastAPI)                        │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐    │
│  │ 策略管理  │  │ 价格查询  │  │ 利润计算  │  │ 认证鉴权  │    │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘    │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                      数据层 (PostgreSQL)                      │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐    │
│  │strategies│  │  items   │  │ prices   │  │  users   │    │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘    │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    定时任务 (APScheduler)                      │
│  ┌──────────────────┐    ┌──────────────────┐               │
│  │  国际服价格抓取   │    │   国服价格抓取    │               │
│  │   (poe.ninja)    │    │  (待实现)        │               │
│  └──────────────────┘    └──────────────────┘               │
└─────────────────────────────────────────────────────────────┘
```

---

## 4. 数据模型

### 4.1 策略表 (strategies)
| 字段 | 类型 | 说明 |
|---|---|---|
| id | SERIAL PK | 主键（内部使用） |
| name | VARCHAR(100) UNIQUE | 策略名称，如 "85贤主"（业务主键） |
| category | VARCHAR(50) | 类别：Boss策略/刷图策略/做装策略 |
| description | TEXT | 策略说明（Markdown） |
| author | VARCHAR(50) | 作者 |
| wiki_url | VARCHAR(500) | Wiki 参考链接 |
| created_at | TIMESTAMP | 创建时间 |
| updated_at | TIMESTAMP | 更新时间 |

**说明**: 策略通过 `name` 字段判断新增或更新，不需要外部指定 id。

### 4.2 策略物品表 (strategy_items)
| 字段 | 类型 | 说明 |
|---|---|---|
| id | SERIAL PK | 主键 |
| strategy_id | INT FK | 关联策略 |
| item_name | VARCHAR(200) | 物品名称（中文，用于展示） |
| query_name_en | VARCHAR(200) | 英文名称（用于国际服价格查询） |
| query_name_cn | VARCHAR(200) | 中文名称（用于国服价格查询） |
| icon_url | VARCHAR(500) | 图标 URL |
| quantity | FLOAT | 数量或掉率 |
| quantity_is_percent | BOOLEAN | true=掉率, false=固定数量 |
| is_input | BOOLEAN | true=成本, false=收入 |
| created_at | TIMESTAMP | 创建时间 |
| updated_at | TIMESTAMP | 更新时间 |

**说明**: 
- `item_name`: 中文名称，用于前端展示
- `query_name_en`: 英文名称，用于国际服（en）价格查询（poe.ninja）
- `query_name_cn`: 中文名称，用于国服（cn）价格查询
- 价格全部自动获取，不支持固定价格覆盖
- 价格存储统一以 `query_name_en`（英文名）作为 `price_history.item_name_en` 的 key，`query_name_cn` 仅作为国服抓取的查询名映射

### 4.3 价格历史表 (price_history)
| 字段 | 类型 | 说明 |
|---|---|---|
| id | SERIAL PK | 主键 |
| item_name_en | VARCHAR(200) | 物品英文名（匹配主键） |
| item_name_cn | VARCHAR(200) | 物品中文名（展示/排查辅助） |
| server | VARCHAR(20) | 服务器：en（国际服）/ cn（国服） |
| league | VARCHAR(50) | 赛季名称 |
| price_chaos | FLOAT | 混沌石价（入库时算好，始终有值） |
| price_divine | FLOAT | 神圣石价（入库时算好，始终有值） |
| chaos_per_divine | FLOAT | 入库时当日汇率快照 |
| recorded_at | TIMESTAMP | 记录时间 |

**索引**: (item_name_en, server, league, recorded_at)

**说明**: 
- `item_name_en`: 物品英文名，作为匹配主键（无论 en/cn 服务器统一用英文名做 key）
- `item_name_cn`: 物品中文名，仅用于前端展示和人工排查辅助，不作为查询条件
- `server`: en=国际服, cn=国服；**同一物品在两个服务器各存一条记录**
- `price_chaos` / `price_divine`: 入库时一次性算好，两个字段都始终有值
- `chaos_per_divine`: 入库时当日的汇率快照（1 divine = ? chaos），用于校验/重算

**入库换算逻辑**（入库时一次性算好，读取直接取值，无需再换算）:
- 抓取返回 divine 原价 → `price_divine` = 原始值，`price_chaos` = 原值 × 当日汇率
- 抓取返回 chaos 原价 → `price_chaos` = 原始值，`price_divine` = 原值 ÷ 当日汇率
- 汇率从 poe.ninja 获取（Currency 类型中的 Divine Orb）

### 4.4 用户表 (users)
| 字段 | 类型 | 说明 |
|---|---|---|
| id | SERIAL PK | 主键 |
| username | VARCHAR(50) UNIQUE | 用户名 |
| password_hash | VARCHAR(200) | 密码哈希 |
| role | VARCHAR(20) | 角色：admin/user |
| created_at | TIMESTAMP | 创建时间 |

### 4.5 利润快照表 (profit_snapshots)
| 字段 | 类型 | 说明 |
|---|---|---|
| id | SERIAL PK | 主键 |
| strategy_id | INT FK | 关联策略 |
| server | VARCHAR(20) | 服务器：en（国际服）/ cn（国服） |
| total_cost_chaos | FLOAT | 总成本（混沌石） |
| total_cost_divine | FLOAT | 总成本（神圣石） |
| total_income_chaos | FLOAT | 总收入（混沌石） |
| total_income_divine | FLOAT | 总收入（神圣石） |
| profit_chaos | FLOAT | 净利润（混沌石） |
| profit_divine | FLOAT | 净利润（神圣石） |
| chaos_per_divine | FLOAT | 计算时汇率快照（1 divine = ? chaos） |
| calculated_at | TIMESTAMP | 计算时间 |

**说明**: 成本/收入/利润均按 en/cn 服务器分别计算并存储（同一策略每服务器一条快照），`chaos_per_divine` 记录计算当时汇率，保证历史快照可追溯、可重算。

### 4.6 物品名称映射表 (item_aliases)
| 字段 | 类型 | 说明 |
|---|---|---|
| id | SERIAL PK | 主键 |
| item_name_en | VARCHAR(200) | 英文规范名（对应 price_history.item_name_en） |
| alias | VARCHAR(200) | 别名（中文/简写/历史名） |
| server | VARCHAR(20) | 适用服务器（en/cn，null 表示通用） |

**索引**: (item_name_en, server)

**说明**: 
- 解决抓取时物品名称匹配问题：poe.ninja 返回的名称与 YAML 中 `query_name_en` 不一致时，通过别名映射到规范名
- 国服抓取时，用别名（中文名）查询并映射到英文规范名，统一存储 key
- 由 `core/mapper.py` 提供访问

### 4.7 汇率表 (divine_rates)
| 字段 | 类型 | 说明 |
|---|---|---|
| id | SERIAL PK | 主键 |
| server | VARCHAR(20) | en（国际服）/ cn（国服） |
| league | VARCHAR(50) | 赛季 |
| chaos_per_divine | FLOAT | 当日汇率（1 divine = ? chaos） |
| recorded_at | TIMESTAMP | 记录时间 |

**索引**: (server, league, recorded_at)

**说明**:
- 独立记录每日汇率走势（`price_history` 各条已冗余存快照，此表用于汇率走势分析和校验）
- 抓取价格时同步记录当日汇率
- 7天汇率走势可由此表直接查询

---

## 5. API 设计

**路由与模块映射**：每个业务模块的 `controller.py` 对应一组 API 前缀，统一在 `main.py` 注册。

| 模块 | controller.py | API 前缀 |
|---|---|---|
| strategy | `modules/strategy/controller.py` | `/api/strategies` |
| price | `modules/price/controller.py` | `/api/prices` |
| profit | `modules/profit/controller.py` | `/api/profit` |
| auth | `modules/auth/controller.py` | `/api/auth` |
| config | `core/config.py`（通用） | `/api/config` |

### 5.1 策略相关
```
GET    /api/strategies              # 获取策略列表
GET    /api/strategies/{name}       # 获取策略详情（通过 name）
POST   /api/strategies              # 创建策略（需登录，name 重复则更新）
PUT    /api/strategies/{name}       # 更新策略（需登录）
DELETE /api/strategies/{name}       # 删除策略（需登录）
```

### 5.2 价格相关
```
GET    /api/prices/{item_name}      # 获取物品当前价格（支持 ?server=en|cn）
GET    /api/prices/{item_name}/history  # 获取价格历史（支持 ?server=en|cn）
POST   /api/prices/refresh          # 手动刷新价格（需登录）
```

### 5.3 利润计算
```
GET    /api/strategies/{name}/profit  # 计算当前利润（支持 ?server=en|cn）
GET    /api/strategies/{name}/profit/history  # 获取利润历史（支持 ?server=en|cn）
```

**利润计算规则**:
- 所有物品价格统一从 `price_history` 读取（已含 chaos 和 divine 两个口径），按 `item_name_en + server` 匹配
- 成本项（is_input=true）求和 → `total_cost`；收入项（is_input=false）求和 → `total_income`
- 利润 = 总收入 - 总成本，chao/divine 两个口径分别计算
- 计算时记录当日汇率快照 `chaos_per_divine`，写入 `profit_snapshots`
- 同一策略按 en/cn 服务器分别计算（每服务器一条快照）

**7天走势切换货币（chaos ↔ divine）**:
- `profit/history` 返回 7 天内每日快照，每点已含 `profit_chaos` / `profit_divine`
- 每个时间点均使用**当日汇率**计算，不存在"用最新汇率换算历史"的失真问题
- 前端切换货币时直接读取对应字段渲染，无需二次请求

### 5.4 认证相关
```
POST   /api/auth/login              # 登录
POST   /api/auth/logout             # 登出
GET    /api/auth/me                 # 获取当前用户
```

### 5.5 配置相关
```
POST   /api/config/reload           # 重新加载 YAML 配置（需登录）
```

---

## 6. 目录结构

```
POE/
├── backend/
│   ├── pyproject.toml
│   ├── alembic.ini                 # 数据库迁移配置
│   ├── alembic/                    # 迁移脚本
│   │
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                 # FastAPI 入口：加载配置/日志/数据库，注册模块路由
│   │   │
│   │   ├── core/                   # 通用基础设施（所有模块共用）
│   │   │   ├── __init__.py
│   │   │   ├── config.py           # 动态配置加载（settings.yaml + 热重载）
│   │   │   ├── log.py              # 日志模块（统一 logger 工厂）
│   │   │   ├── database.py         # 数据库连接池、事务、会话管理
│   │   │   ├── models.py           # SQLAlchemy 基类与通用模型
│   │   │   ├── exception.py        # 业务异常 + 全局异常处理器
│   │   │   ├── response.py         # 统一响应封装（code/msg/data）
│   │   │   ├── security.py         # JWT 认证、密码哈希
│   │   │   ├── client.py           # HTTP 客户端封装（超时/重试/限速）
│   │   │   ├── mapper.py           # 物品名称映射（item_aliases 表访问）
│   │   │   ├── cache.py            # 热点数据缓存（TTL 内存/Redis）
│   │   │   └── tasks.py            # APScheduler 定时任务调度器
│   │   │
│   │   ├── modules/                # 业务模块（按业务拆分，每模块五层）
│   │   │   ├── __init__.py
│   │   │   │
│   │   │   ├── strategy/           # 策略模块
│   │   │   │   ├── __init__.py
│   │   │   │   ├── controller.py   # 路由层（策略 API）
│   │   │   │   ├── biz.py          # 业务编排层（YAML 同步、编排 service）
│   │   │   │   ├── service.py      # 服务层（策略核心逻辑）
│   │   │   │   ├── dto.py          # 请求/响应模型（Pydantic）
│   │   │   │   └── dao.py          # 数据访问层（strategy/strategy_items 表）
│   │   │   │
│   │   │   ├── price/              # 价格模块
│   │   │   │   ├── __init__.py
│   │   │   │   ├── controller.py   # 路由层（价格 API）
│   │   │   │   ├── biz.py          # 业务编排层（抓取调度、汇率换算）
│   │   │   │   ├── service.py      # 服务层（价格核心逻辑）
│   │   │   │   ├── dto.py          # 价格请求/响应模型
│   │   │   │   └── dao.py          # 数据访问层（price_history/divine_rates 表）
│   │   │   │
│   │   │   ├── profit/             # 利润模块
│   │   │   │   ├── __init__.py
│   │   │   │   ├── controller.py   # 路由层（利润 API）
│   │   │   │   ├── biz.py          # 业务编排层（利润计算编排）
│   │   │   │   ├── service.py      # 服务层（利润计算逻辑）
│   │   │   │   ├── dto.py          # 利润请求/响应模型
│   │   │   │   └── dao.py          # 数据访问层（profit_snapshots 表）
│   │   │   │
│   │   │   └── auth/               # 认证模块
│   │   │       ├── __init__.py
│   │   │       ├── controller.py   # 路由层（登录/登出/me）
│   │   │       ├── biz.py          # 业务编排层（认证编排）
│   │   │       ├── service.py      # 服务层（JWT 签发校验）
│   │   │       ├── dto.py          # 认证请求/响应模型
│   │   │       └── dao.py          # 数据访问层（users 表）
│   │   │
│   │   ├── scrapers/               # 价格抓取器（通用外部接入）
│   │   │   ├── __init__.py
│   │   │   ├── base.py             # 抓取器抽象基类
│   │   │   ├── poe_ninja.py        # 国际服（en）
│   │   │   └── poe_cn.py           # 国服（cn，待实现）
│   │   │
│   │   └── tasks/                  # 定时任务
│   │       ├── __init__.py
│   │       └── price_update.py     # 价格定时抓取任务
│   │
│   ├── config/                     # 配置文件
│   │   ├── settings.yaml           # 应用配置
│   │   ├── strategies/             # 策略 YAML 配置（每个策略一个文件）
│   │   │   ├── maven_85.yaml
│   │   │   ├── maven_90.yaml
│   │   │   └── ...
│   │   └── users.yaml              # 用户配置
│   │
│   └── tests/
│
├── frontend/
│   ├── package.json
│   ├── vite.config.ts
│   ├── tsconfig.json
│   ├── src/
│   │   ├── main.ts
│   │   ├── App.vue
│   │   ├── router/
│   │   │   └── index.ts
│   │   ├── stores/
│   │   │   ├── strategy.ts
│   │   │   └── auth.ts
│   │   ├── views/
│   │   │   ├── StrategyList.vue
│   │   │   ├── StrategyDetail.vue
│   │   │   └── AdminPanel.vue
│   │   ├── components/
│   │   │   ├── PriceChart.vue
│   │   │   ├── ItemTable.vue
│   │   │   ├── ProfitCard.vue
│   │   │   └── ServerSwitch.vue
│   │   ├── api/
│   │   │   └── index.ts
│   │   └── types/
│   │       └── index.ts
│   └── public/
│
└── doc/
    └── design.md
```

### 6.1 通用模块设计（core/）

所有业务模块共享的基础设施，统一在 `main.py` 启动时初始化，业务模块通过依赖注入使用。

| 模块 | 文件 | 职责 |
|---|---|---|
| 动态配置加载 | `core/config.py` | 加载 `config/settings.yaml`，支持 `POST /api/config/reload` 热重载；提供全局配置对象 |
| 日志 | `core/log.py` | 统一 logger 工厂，按模块命名；格式化输出、分级（DEBUG/INFO/ERROR）、文件+控制台双输出；所有模块用 `get_logger(__name__)` 引入 |
| 数据库连接池 | `core/database.py` | SQLAlchemy `create_engine` + 连接池（pool_size/max_overflow），会话工厂 `SessionLocal`，提供 `get_db` 依赖 |
| 事务管理 | `core/database.py` | 事务上下文管理器（`@with_transaction`），自动 commit/rollback；DAO 层方法自动纳入事务 |
| 数据库基类 | `core/models.py` | `Base`（Declarative Base）+ 通用审计字段（created_at/updated_at） |
| 统一异常 | `core/exception.py` | `BusinessException` + FastAPI 全局异常处理器，统一错误返回 |
| 统一响应 | `core/response.py` | 响应封装 `{code, msg, data}`，成功/失败统一出口 |
| 认证安全 | `core/security.py` | JWT 签发/校验、密码哈希（bcrypt）、依赖项 `get_current_user` |
| HTTP 客户端 | `core/client.py` | aiohttp/httpx 封装，统一超时、重试、限速；供 scrapers 抓取复用 |
| 名称映射 | `core/mapper.py` | 物品名称映射表 `item_aliases` 访问：中文/别名 ↔ 英文规范名转换，解决名称匹配 |
| 缓存 | `core/cache.py` | 热点数据 TTL 缓存（内存/Redis），用于高频价格/利润查询，降低 DB 压力 |
| 定时调度 | `core/tasks.py` | APScheduler 调度器，注册/启停定时任务 |

### 6.2 分层调用规范

业务模块采用 Java 风格五层结构，**严格单向依赖**，禁止跨层/反向调用：

```
controller → biz → service → dao → (core.database / core.models)
                              ↘ dto
```

| 层 | 职责 | 禁止事项 |
|---|---|---|
| controller | 路由入口，参数校验，调用 biz，返回统一响应 | 不写业务逻辑、不直接操作 dao |
| biz | 业务编排：跨 service 组合、事务边界、YAML 同步调度 | 不直接写 SQL，不实现核心算法 |
| service | 核心业务逻辑：利润计算、价格换算等 | 不直接操作 HTTP 请求对象 |
| dao | 数据访问：SQLAlchemy 查询/写入，对应数据表 | 不包含业务判断 |
| dto | 请求/响应模型（Pydantic），层间数据传递 | 不含逻辑 |

**核心原则**：
- controller 只能调 biz；biz 调 service；service 调 dao。**严禁跨层调用**（controller 直接调 dao/service）。
- 所有模块引入日志（`core/log.py`）与配置（`core/config.py`），统一使用通用组件。

---

## 7. YAML 配置格式

### 7.1 策略配置 (config/strategies/maven_85.yaml)
```yaml
name: "85贤主"
category: "Boss策略"
author: "admin"
description: |
  物品掉落数据来自 https://www.poewiki.net/wiki/The_Maven
wiki_url: "https://www.poewiki.net/wiki/The_Maven"

items:
  # 成本项
  - item_name: "现实碎片"
    query_name_en: "Reality Fragment"
    query_name_cn: "现实碎片"
    quantity: 4
    quantity_is_percent: false
    is_input: true
    
  # 收入项
  - item_name: "未鉴定的不可能逃脱 (iLvl 87)"
    query_name_en: "Unidentified Impossible Escape (iLvl 87)"
    query_name_cn: "未鉴定的不可能逃脱 (iLvl 87)"
    quantity: 0.32
    quantity_is_percent: true
    is_input: false
    
  - item_name: "维里迪的面纱"
    query_name_en: "Viridi's Veil"
    query_name_cn: "维里迪的面纱"
    quantity: 0.52
    quantity_is_percent: true
    is_input: false
    
  - item_name: "女神之恩"
    query_name_en: "Grace of the Goddess"
    query_name_cn: "女神之恩"
    quantity: 0.14
    quantity_is_percent: true
    is_input: false
    
  - item_name: " progeny"
    query_name_en: "Progenesis"
    query_name_cn: " progeny"
    quantity: 0.025
    quantity_is_percent: true
    is_input: false
    
  - item_name: "觉醒赋予辅助 (Lvl 1)"
    query_name_en: "Awakened Empower Support (Lvl 1)"
    query_name_cn: "觉醒赋予辅助 (Lvl 1)"
    quantity: 0.006
    quantity_is_percent: true
    is_input: false
    
  - item_name: "觉醒增强辅助 (Lvl 1)"
    query_name_en: "Awakened Enhance Support (Lvl 1)"
    query_name_cn: "觉醒增强辅助 (Lvl 1)"
    quantity: 0.01
    quantity_is_percent: true
    is_input: false
    
  - item_name: "觉醒启迪辅助 (Lvl 1)"
    query_name_en: "Awakened Enlighten Support (Lvl 1)"
    query_name_cn: "觉醒启迪辅助 (Lvl 1)"
    quantity: 0.005
    quantity_is_percent: true
    is_input: false
    
  - item_name: "日蚀辅助 (Lvl 1)"
    query_name_en: "Eclipse Support (Lvl 1)"
    query_name_cn: "日蚀辅助 (Lvl 1)"
    quantity: 0.02
    quantity_is_percent: true
    is_input: false
    
  - item_name: "闪亮遗物钥匙"
    query_name_en: "Shiny Reliquary Key"
    query_name_cn: "闪亮遗物钥匙"
    quantity: 0.007
    quantity_is_percent: true
    is_input: false
    
  - item_name: "潜能珍宝"
    query_name_en: "Curio of Potential"
    query_name_cn: "潜能珍宝"
    quantity: 0.05
    quantity_is_percent: true
    is_input: false
    
  - item_name: "逆转规则辅助 (Lvl 1)"
    query_name_en: "Invert the Rules Support (Lvl 1)"
    query_name_cn: "逆转规则辅助 (Lvl 1)"
    quantity: 0.1
    quantity_is_percent: true
    is_input: false
    
  - item_name: "冲突石"
    query_name_en: "Orb of Conflict"
    query_name_cn: "冲突石"
    quantity: 0.32
    quantity_is_percent: true
    is_input: false
```

**YAML 字段说明：**

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| name | string | 是 | 策略名称（唯一标识） |
| category | string | 是 | 类别：Boss策略/刷图策略/做装策略 |
| author | string | 否 | 作者 |
| description | string | 否 | 策略说明 |
| wiki_url | string | 否 | Wiki 参考链接 |
| items | list | 是 | 物品列表 |

**物品字段说明：**

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| item_name | string | 是 | 物品名称（中文，用于展示） |
| query_name_en | string | 是 | 英文名称（用于国际服价格查询） |
| query_name_cn | string | 是 | 中文名称（用于国服价格查询） |
| quantity | float | 是 | 数量或掉率 |
| quantity_is_percent | bool | 是 | true=掉率, false=固定数量 |
| is_input | bool | 是 | true=成本, false=收入 |

**说明**: 
- `item_name`: 中文名称，用于前端展示
- `query_name_en`: 英文名称，用于国际服价格查询（poe.ninja）
- `query_name_cn`: 中文名称，用于国服价格查询
- 价格全部自动获取，支持国际服/国服整体切换

### 7.2 用户配置 (config/users.yaml)
```yaml
users:
  - username: "admin"
    password: "admin123"  # 启动时会哈希存储
    role: "admin"
    
  - username: "viewer"
    password: "viewer123"
    role: "user"
```

### 7.3 应用配置 (config/settings.yaml)
```yaml
app:
  name: "POE Strategy Analyzer"
  version: "0.1.0"
  
server:
  host: "0.0.0.0"
  port: 8000
  
database:
  host: "localhost"
  port: 5432
  name: "poe_strategy"
  user: "postgres"
  password: "postgres"
  
scraper:
  # 价格更新间隔（分钟）
  update_interval: 30
  # 默认服务器
  default_server: "en"
  # 默认赛季
  default_league: "allflame"
  
poe_ninja:
  base_url: "https://poe.ninja/api"
  
auth:
  # JWT 密钥
  secret_key: "your-secret-key-change-in-production"
  # Token 过期时间（小时）
  token_expire_hours: 24
```

---

## 8. 价格抓取器设计

### 8.1 基类
```python
class BasePriceScraper(ABC):
    @abstractmethod
    async def get_price(self, query_name_en: str, query_name_cn: str) -> Optional[dict]:
        """获取单个物品当前价格，返回 {"chaos": float, "divine": float}"""
        pass
    
    @abstractmethod
    async def get_price_history(self, query_name_en: str, query_name_cn: str, days: int = 7) -> list[dict]:
        """获取价格历史"""
        pass
    
    @abstractmethod
    async def batch_get_prices(self, items: list[dict]) -> dict[str, dict]:
        """批量获取价格，items 包含 query_name_en 和 query_name_cn"""
        pass
```

### 8.2 国际服实现 (poe.ninja)
- API: `https://poe.ninja/api/data/items?league={league}&type={type}`
- 通过 `query_name_en` 匹配物品名称
- 自动获取混沌石和神圣石价格

### 8.3 国服实现（待开发）
- 预留接口，后续实现
- 价格全部自动获取，不支持固定价格覆盖

---

## 9. 实现步骤

### Phase 1: 基础框架搭建 (1-2天)
- [ ] 初始化后端项目（uv + FastAPI）
- [ ] 配置 PostgreSQL 连接
- [ ] 创建数据库模型和迁移
- [ ] 实现基础 API 框架
- [ ] 初始化前端项目（Vue 3 + Vite）
- [ ] 配置路由和基础布局

### Phase 2: 策略管理 (1-2天)
- [ ] 设计 YAML 配置格式
- [ ] 实现 YAML 文件夹加载（扫描 config/strategies/ 下所有 .yaml 文件）
- [ ] 实现策略同步到数据库（name 存在则更新，不存在则新增）
- [ ] 实现策略列表 API
- [ ] 实现策略详情 API
- [ ] 前端策略列表页面
- [ ] 前端策略详情页面

### Phase 3: 价格抓取 (2-3天)
- [ ] 实现 poe.ninja 抓取器
- [ ] 实现价格存储和查询
- [ ] 实现定时任务（APScheduler）
- [ ] 实现价格历史 API
- [ ] 前端价格图表组件

### Phase 4: 利润计算 (1天)
- [ ] 实现利润计算逻辑
- [ ] 实现利润快照存储
- [ ] 实现利润历史 API
- [ ] 前端利润展示组件

### Phase 5: 认证和管理 (1-2天)
- [ ] 实现用户模型
- [ ] 实现登录/登出 API
- [ ] 实现 JWT 认证
- [ ] 前端登录页面
- [ ] 前端管理后台（基础）

### Phase 6: 服务器切换 (1天)
- [ ] 实现服务器切换逻辑
- [ ] 前端服务器切换组件
- [ ] 国服价格抓取器预留接口

### Phase 7: 优化和部署 (1-2天)
- [ ] 错误处理和日志
- [ ] 性能优化
- [ ] Docker 部署配置
- [ ] 文档完善

---

## 10. 关键决策

| 决策点 | 选择 | 原因 |
|---|---|---|
| 策略管理 | YAML 配置 | 初期简单，后续可升级到管理页面 |
| 用户认证 | 固定账号密码 | 满足基本需求，不增加复杂度 |
| 价格数据源 | poe.ninja | 国际服数据最完整 |
| 国服价格 | 预留接口 | 先跑通国际服，国服后续实现 |
| 数据库 | PostgreSQL | 用户指定，适合生产环境 |

---

## 11. 风险点

| 风险 | 影响 | 缓解措施 |
|---|---|---|
| poe.ninja API 变更 | 价格抓取失败 | 抽象抓取器接口，便于切换 |
| 国服价格数据源 | 无法获取国服价格 | 先实现国际服，国服后续开发 |
| 物品名称匹配 | 价格匹配错误 | 建立物品名称映射表 |
| 价格更新频率 | 数据不及时 | 可配置更新间隔，支持手动刷新 |
