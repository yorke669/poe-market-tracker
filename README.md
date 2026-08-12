# POE 策略收益分析系统

POE（流放之路）策略收益分析系统。后端基于 FastAPI + SQLAlchemy + PostgreSQL，采用 Java 风格五层分层架构。目前仅实现后端，前端规划中。

- 后端代码：`backend/`
- 设计文档：`doc/design.md`

---

## 快速开始（后端启动 + 测试）

### 1. 环境要求

| 依赖 | 版本 |
|---|---|
| Python | 3.11+（推荐 3.11~3.13） |
| uv | 最新版 |
| PostgreSQL | 目标库：`192.168.9.16:54321/test`（库名 `test`） |

> **数据库等敏感配置通过 `.env` 文件加载**（详见下方「配置」章节），不要写在 `settings.yaml` 中。

### 2. 配置 .env（数据库连接）

首次使用先创建 `.env`（含数据库连接串与密码，该文件已被 `.gitignore` 忽略，不会提交）：

```bash
cd /Users/xingyuke/Windows/code/ai/POE/backend
cp .env.example .env      # 按需修改 DATABASE_URL 等
```

`.env.example` 中已含默认数据库连接，确认无误即可直接使用。

### 3. 安装依赖

```bash
cd /Users/xingyuke/Windows/code/ai/POE/backend
uv sync
```

首次会自动创建 `.venv` 虚拟环境并安装 `pyproject.toml` 中的所有依赖。

### 4. 建表（首次启动前需执行一次）

> 建表**不再随应用启动自动执行**，改为通过脚本手动触发。

```bash
cd /Users/xingyuke/Windows/code/ai/POE/backend
uv run python scripts/init_db.py
```

输出 `建表完成，共 5 张表: strategies, strategy_items, price_history, item_aliases, divine_rates` 即成功。

> 如需重建（危险，会清空数据）：
> ```bash
> uv run python scripts/init_db.py --drop
> ```

### 5. 启动后端服务

```bash
# 终端 1：启动服务
cd /Users/xingyuke/Windows/code/ai/POE/backend
uv run uvicorn app.main:app --host 127.0.0.1 --port 8000
```

启动时会自动完成：
1. 扫描 `config/strategies/*.yaml` 并同步到数据库
2. 日志写入 `logs/app.log`

看到以下日志说明启动成功：
```
INFO | app.modules.strategy.biz | YAML 同步完成，共 1 个策略
INFO | app.main | 应用启动完成: POE Strategy Analyzer v0.1.0
INFO: Uvicorn running on http://127.0.0.1:8000
```

### 6. 运行接口测试

**另开一个终端**（后端服务保持运行）：

```bash
cd /Users/xingyuke/Windows/code/ai/POE/backend
uv run python tests/api_test.py
```

预期输出：`测试结果: PASS=23 FAIL=0 全部测试通过 ✔`

> 默认连接 `http://127.0.0.1:8000`；若后端在其他地址，用环境变量指定：
> ```bash
> BASE_URL=http://192.168.x.x:8000 uv run python tests/api_test.py
> ```

测试覆盖内容（23 项断言）：
- 健康检查 / 数据库建表
- YAML 策略同步
- 策略 CRUD（增 / 查 / 改 / 删）
- 价格手动刷新（抓取 + 汇率换算入库）
- 价格当前价 / 历史查询与换算正确性
- 错误处理（cn 预留、参数校验、不存在资源 404）

### 7. 配置说明（.env 加载）

配置加载优先级（低 → 高）：

```
config/settings.yaml  <  .env / 环境变量
```

- **基础配置**（非敏感项）写在 `backend/config/settings.yaml`
- **敏感配置**（数据库连接串、密码等）写在 `backend/.env`，该文件已加入 `.gitignore` 不会提交

`.env` 变量命名规则：`APP_` 前缀 + 双下划线 `__` 分隔层级 + 大写下划线字段名。

| .env 变量 | 覆盖的配置项 |
|---|---|
| `DATABASE_URL` | `database.url`（兼容写法） |
| `APP_DATABASE__URL` | `database.url` |
| `APP_DATABASE__POOL_SIZE` | `database.pool_size` |
| `APP_SCRAPER__MOCK_ENABLED` | `scraper.mock_enabled` |
| `APP_SERVER__HOST` | `server.host` |
| `APP_LOGGING__LEVEL` | `logging.level` |

完整示例见 `backend/.env.example`。

---

## 手动接口验证（可选）

后端运行后，可用 curl 逐条验证接口：

```bash
# 健康检查
curl http://127.0.0.1:8000/api/health

# 策略列表
curl http://127.0.0.1:8000/api/strategies

# 刷新全部策略物品价格（需能访问 poe.ninja 或开启 mock）
curl -X POST http://127.0.0.1:8000/api/prices/refresh \
  -H "Content-Type: application/json" -d '{"server":"en"}'

# 查询某个物品当前价（URL 中的空格用 %20 编码）
curl "http://127.0.0.1:8000/api/prices/Reality%20Fragment?server=en"

# 查询 7 天价格历史
curl "http://127.0.0.1:8000/api/prices/Reality%20Fragment/history?server=en&days=7"
```

统一响应结构：`{ "code": 0, "msg": "success", "data": ... }`，`code=0` 表示成功。

---

## 目录结构

```
POE/
├── backend/                    # 后端
│   ├── app/
│   │   ├── main.py             # FastAPI 入口：启动时 YAML 同步 + 路由注册
│   │   ├── core/               # 通用基础设施
│   │   │   ├── config.py       # 配置加载（settings.yaml + .env）
│   │   │   ├── database.py     # 连接池 + 会话 + 事务
│   │   │   ├── models.py       # 全部数据表
│   │   │   ├── exception.py    # 统一异常处理
│   │   │   ├── response.py     # 统一响应 {code,msg,data}
│   │   │   ├── client.py       # httpx 封装（超时/重试）
│   │   │   └── log.py          # 统一日志（控制台 + 文件）
│   │   ├── modules/
│   │   │   ├── strategy/       # 策略模块（controller/biz/service/dto/dao）
│   │   │   └── price/          # 价格模块（controller/biz/service/dto/dao）
│   │   └── scrapers/
│   │       ├── base.py         # 抓取器抽象基类
│   │       └── poe_ninja.py    # 国际服(en)抓取（含 mock 降级）
│   ├── scripts/
│   │   └── init_db.py          # 建表脚本（手动执行，不再随启动自动建表）
│   ├── config/
│   │   ├── settings.yaml       # 应用配置（数据库、连接池、日志、抓取）
│   │   └── strategies/         # 策略 YAML 配置
│   ├── tests/
│   │   └── api_test.py         # 接口级测试
│   └── pyproject.toml
├── doc/
│   └── design.md               # 设计文档
└── README.md
```

## API 一览

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | /api/health | 健康检查 |
| GET | /api/strategies | 策略列表 |
| GET | /api/strategies/{name} | 策略详情 |
| POST | /api/strategies | 创建策略（name 重复则更新） |
| PUT | /api/strategies/{name} | 更新策略 |
| DELETE | /api/strategies/{name} | 删除策略 |
| GET | /api/prices/{item_name}?server=en | 物品当前价 |
| GET | /api/prices/{item_name}/history?server=en&days=7 | 价格历史 |
| POST | /api/prices/refresh | 手动刷新价格（server: en） |

---

## 日志

日志同时输出到控制台与日志文件：

- 文件位置：`backend/logs/app.log`（按天滚动，保留最近 30 天，如 `app.log.2026-08-12`）
- 配置在 `backend/config/settings.yaml` 的 `logging` 段：

```yaml
logging:
  level: "INFO"          # DEBUG / INFO / WARNING / ERROR
  dir: "logs"            # 日志文件目录（相对 backend 根）
  console_enabled: true  # 是否输出到控制台
```

## 说明

- 本次仅实现国际服(en)，国服(cn)接口预留（调用返回"暂未实现"）。
- `backend/config/settings.yaml` 为无密码占位默认值（真实连接串放 `.env`），可提交 git。
- **价格抓取依赖外网**访问 poe.ninja；若测试环境无外网，请保持 `scraper.mock_enabled: true`（用内置测试价格验证流程），生产环境应设为 `false`。

---

## 常用命令速查

```bash
# 进入后端目录
cd /Users/xingyuke/Windows/code/ai/POE/backend

# 安装依赖
uv sync

# 建表（首次）
uv run python scripts/init_db.py

# 启动后端（前台运行，Ctrl+C 停止）
uv run uvicorn app.main:app --host 127.0.0.1 --port 8000

# 运行接口测试（需后端已启动）
uv run python tests/api_test.py
```
