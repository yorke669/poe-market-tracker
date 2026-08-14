# 价格同步方案

> 本文档定义 POE 项目价格数据的同步机制：后台定时同步全部物品、
> 策略内手动同步、物品同步时间展示、以及周期内限流防重复。
> 适用于国际服(en)，league 以 `Allflame` 为例。

---

## 1. 目标

对价格数据 `price_history` 提供统一的同步入口，满足：

1. 后台每小时对所有 `items` 库中的物品同步一次价格（周期可配置）。
2. 在策略页面可对当前策略的物品手动触发同步。
3. 策略页面每个物品展示最近一次同步时间。
4. 避免频繁同步：同一物品在当前同步周期内已同步过，则不再重复同步。

---

## 2. 同步周期配置

`config/settings.yaml` 的 `scraper` 段新增同步周期（分钟）：

```yaml
scraper:
  update_interval: 30          # 原：抓取间隔（保留）
  sync_interval_minutes: 60    # 价格同步周期，默认每小时一次，可配置
  default_server: "en"
  default_league: "Allflame"
  mock_enabled: false
```

`core/config.py` 的 `ScraperConfig` 增加字段 `sync_interval_minutes: int = 60`。
周期为全局配置，可通过环境变量 `APP_SCRAPER__SYNC_INTERVAL_MINUTES` 覆盖。

---

## 3. 同步状态来源：记录在 item 上

**最新同步时间直接记录到 `items` 表**（不新增表，也不查 price_history），且**区分国服/国际服**：

| 字段 | 类型 | 说明 |
|---|---|---|
| `last_sync_time_en` | datetime | 国际服(en)最近成功同步时间 |
| `last_sync_time_cn` | datetime | 国服(cn)最近成功同步时间（预留） |

`price_history` 仍只承担"价格历史"职责（记录每次价格点）；同步状态/同步时间不再依赖它。

这样做的理由：
- 同步时间是物品自身的属性，按服记录语义清晰，直接读 item 字段即可，无需每次查 price_history 最近记录。
- 天然区分国服/国际服两个时间，前端可分别展示。
- 同步成功即更新对应服的 `last_sync_time_xx` 字段，失败不更新。

---

## 4. 同步触发方式

### 4.1 后台定时同步（调度器：APScheduler）

定时调度采用 **APScheduler（BackgroundScheduler + interval 作业）**，而非简单线程循环。理由：

- **页面开关需运行时动态启停**：开启/关闭后台同步本质是运行时新增/暂停/恢复一个 interval 作业，
  APScheduler 原生支持 `add_job` / `pause_job` / `resume_job` / `remove_job`，配置改动立即生效，无需重启。
  简单线程循环的开关要么靠标志位轮询、要么重启线程，周期改动也需手动处理，较繁琐。
- **容错**：单次同步异常由调度器隔离，不会打断后台任务；错过周期可 misfire 补偿。

任务内容：按 `sync_interval_minutes` 周期遍历 `items` 库全部物品，逐物品执行「单物品同步」
（先抓当日汇率快照 `divine_rates`，再拉价写入 `price_history`，含限流判断）。

### 4.2 策略内手动同步

`POST /api/prices/sync`，请求体可选指定 `strategy_uuid`：

- 不指定：同步全部 `items`。
- 指定策略：仅同步该策略关联的物品（经 `strategy_items` 取 item_uuid 去重）。

手动同步同样受限流规则约束（同一物品周期内已同步则跳过）。

### 4.3 页面配置后台同步开关

后台同步的**是否开启**由页面配置（运行时生效，不重启进程）：

- 配置项：`后台同步开关`（on/off）与 `同步周期 sync_interval_minutes`。
- 存储：存数据库（`settings` 表，key-value），页面读写。
- 生效：页面开启 → APScheduler `add_job`（或已暂停则 `resume_job`）；
  关闭 → `pause_job`（或 `remove_job`）；改周期 → `reschedule_job`。
- 提供接口：`GET /api/sync-settings`（读当前开关+周期）、`PUT /api/sync-settings`（改开关/周期并即时生效）。

---

## 5. 限流规则（防频繁同步）

同步任一物品前，读该 item 对应服的 `last_sync_time_{server}` 字段：

```
若 last_sync_time 存在 且 last_sync_time + sync_interval_minutes > now
  → 判定"本周期内已同步"，跳过该物品
否则
  → 执行抓价入库（写 price_history），成功后更新 item.last_sync_time = now
```

要点：
- 限流以**物品维度**判断，而非整个同步动作，避免单物品失败阻塞其他物品。
- 同步成功后 item 的 `last_sync_time_{server}` 才更新；失败不更新，下一周期可重试。
- 首次同步（对应字段为空）不受限，直接执行。

---

## 6. 同步时间展示

策略详情页每个物品展示其最近同步时间：

- 来源：该 item 的 `last_sync_time_en`（当前查看国际服时）/ `last_sync_time_cn`（国服时）。
- 展示位置：策略详情物品表格中价格列旁，或价格下方小字，格式如 `最近同步 13:45`。
- 对应字段为空：显示「未同步」。
- 前端由策略详情接口返回每个物品的 `last_sync_time`（按当前 server）字段后渲染。

---

## 7. 相关接口

| 方法 | 路径 | 说明 |
|---|---|---|
| POST | `/api/prices/sync` | 手动同步（可选 strategy_uuid 限定；走限流） |
| GET | `/api/sync-settings` | 读后台同步开关 + 周期 |
| PUT | `/api/sync-settings` | 改开关/周期并即时生效（add/pause/resume/reschedule job） |
| GET | `/api/prices/{item_name}` | 查当前价（返回 recorded_at，即最近价格时间） |
| GET | `/api/prices/{item_name}/history` | 查历史（points 含 recorded_at） |

策略详情返回中为每个物品附带 `last_sync_time`（按当前 server 取 item 的 `last_sync_time_en`/`last_sync_time_cn`）。
