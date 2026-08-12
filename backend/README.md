# POE 后端

POE 策略收益分析系统后端，FastAPI + SQLAlchemy + PostgreSQL，Java 风格五层分层架构。

---

## 快速开始（启动 + 测试）

### 1. 环境要求

| 依赖 | 版本 |
|---|---|
| Python | 3.11+（推荐 3.11~3.13） |
| uv | 最新版 |
| PostgreSQL | 目标库：`192.168.9.16:54321/test`（库名 `test`） |

> 数据库连接配置在 `config/settings.yaml` 的 `database.url`，如连接不同数据库直接改这里即可。

### 2. 安装依赖

```bash
cd /Users/xingyuke/Windows/code/ai/POE/backend
uv sync
```

首次会自动创建 `.venv` 虚拟环境并安装 `pyproject.toml` 中的所有依赖。

### 3. 启动后端服务

```bash
# 终端 1：启动服务
cd /Users/xingyuke/Windows/code/ai/POE/backend
uv run uvicorn app.main:app --host 127.0.0.1 --port 8000
```

启动时会自动完成：
1. 连接 PostgreSQL 数据库并建表（`strategies` / `strategy_items` / `price_history` / `item_aliases` / `divine_rates` 共 5 张表）
2. 扫描 `config/strategies/*.yaml` 并同步到数据库
3. 日志写入 `logs/app.log`

看到以下日志说明启动成功：
```
INFO | app.core.database | 建表完成
INFO | app.modules.strategy.biz | YAML 同步完成，共 1 个策略
INFO | app.main | 应用启动完成: POE Strategy Analyzer v0.1.0
INFO: Uvicorn running on http://127.0.0.1:8000
```

### 4. 运行接口测试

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
backend/
├── app/
│   ├── main.py                 # FastAPI 入口：建表 + 启动时 YAML 同步 + 路由注册
│   ├── core/                   # 通用基础设施
│   │   ├── config.py           # settings.yaml 配置加载（含连接池参数）
│   │   ├── database.py         # 连接池 + 会话 + 事务
│   │   ├── models.py           # 全部数据表
│   │   ├── exception.py        # 统一异常处理
│   │   ├── response.py         # 统一响应 {code,msg,data}
│   │   ├── client.py           # httpx 封装（超时/重试）
│   │   └── log.py              # 统一日志（控制台 + 文件）
│   ├── modules/
│   │   ├── strategy/           # 策略模块（controller/biz/service/dto/dao）
│   │   └── price/              # 价格模块（controller/biz/service/dto/dao）
│   └── scrapers/
│       ├── base.py             # 抓取器抽象基类
│       └── poe_ninja.py        # 国际服(en)抓取（含 mock 降级）
├── config/
│   ├── settings.yaml           # 应用配置（数据库、连接池、日志、抓取）
│   └── strategies/             # 策略 YAML 配置
├── tests/
│   └── api_test.py             # 接口级测试
└── pyproject.toml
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
- 配置在 `config/settings.yaml` 的 `logging` 段：

```yaml
logging:
  level: "INFO"          # DEBUG / INFO / WARNING / ERROR
  dir: "logs"            # 日志文件目录（相对 backend 根）
  console_enabled: true  # 是否输出到控制台
```

## 说明

- 本次仅实现国际服(en)，国服(cn)接口预留（调用返回"暂未实现"）。
- `config/settings.yaml` 含数据库密码，已加入 `.gitignore` 不会提交。
- **价格抓取依赖外网**访问 poe.ninja；若测试环境无外网，请保持 `scraper.mock_enabled: true`（用内置测试价格验证流程），生产环境应设为 `false`。

---

## 常用命令速查

```bash
# 安装依赖
uv sync

# 启动后端（前台运行，Ctrl+C 停止）
uv run uvicorn app.main:app --host 127.0.0.1 --port 8000

# 运行接口测试（需后端已启动）
uv run python tests/api_test.py
```
