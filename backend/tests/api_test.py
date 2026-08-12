"""POE 后端接口级测试脚本。

通过 httpx 调用运行中的 FastAPI 服务，验证全流程：
建表(health) → YAML 同步 → 策略 CRUD → 价格 refresh → 价格查询 → 错误处理。

前置条件：后端已启动（默认 http://127.0.0.1:8000）。
运行方式：
    cd backend && uv run python tests/api_test.py
    # 或指定 BASE_URL
    BASE_URL=http://127.0.0.1:8000 uv run python tests/api_test.py
"""
from __future__ import annotations

import os
import sys
from typing import Any, Dict

import httpx

BASE_URL = os.getenv("BASE_URL", "http://127.0.0.1:8000")

TEST_STRATEGY = {
    "name": "接口测试策略",
    "category": "刷图策略",
    "author": "tester",
    "description": "由接口测试创建",
    "items": [
        {
            "item_name": "测试物品A",
            "query_name_en": "Reality Fragment",
            "query_name_cn": "现实碎片",
            "quantity": 4,
            "quantity_is_percent": False,
            "is_input": True,
        },
        {
            "item_name": "测试物品B",
            "query_name_en": "Orb of Conflict",
            "query_name_cn": "冲突石",
            "quantity": 0.5,
            "quantity_is_percent": True,
            "is_input": False,
        },
    ],
}

PASS = 0
FAIL = 0


def check(name: str, cond: bool, detail: str = "") -> None:
    """断言并统计。"""
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"  [PASS] {name}")
    else:
        FAIL += 1
        print(f"  [FAIL] {name} {detail}")


def expect_ok(resp: httpx.Response, name: str) -> Dict[str, Any]:
    """断言统一响应 code=0，返回 data。"""
    try:
        body = resp.json()
    except Exception:
        check(name, False, f"响应非 JSON: {resp.text[:200]}")
        return {}
    ok = body.get("code") == 0
    check(name, ok, f"body={body}")
    return body.get("data") or {}


def test_health(client: httpx.Client) -> None:
    print("\n== 1. 健康检查（验证应用启动与数据库建表）==")
    resp = client.get("/api/health")
    body = resp.json()
    check("health 返回 code=0", body.get("code") == 0, f"body={body}")


def test_strategy_sync(client: httpx.Client) -> None:
    print("\n== 2. YAML 同步（启动时已同步 maven_85.yaml）==")
    resp = client.get("/api/strategies")
    data = expect_ok(resp, "策略列表接口返回成功")
    check("策略列表包含 85贤主", any(s["name"] == "85贤主" for s in data), f"data={data}")
    # 85贤主 应有 13 个物品
    maven = next((s for s in data if s["name"] == "85贤主"), None)
    check("85贤主 有 13 个物品", bool(maven) and len(maven["items"]) == 13, f"items={len(maven['items']) if maven else 'none'}")


def test_strategy_crud(client: httpx.Client) -> None:
    print("\n== 3. 策略 CRUD ==")
    # 3.1 详情（存在）
    resp = client.get(f"/api/strategies/{TEST_STRATEGY['name']}")
    if resp.json().get("code") != 0:
        # 不存在则先创建
        client.post("/api/strategies", json=TEST_STRATEGY)
    resp = client.get(f"/api/strategies/{TEST_STRATEGY['name']}")
    data = expect_ok(resp, "获取策略详情成功")
    check("详情名称正确", data.get("name") == TEST_STRATEGY["name"], f"name={data.get('name')}")

    # 3.2 更新（upsert）
    updated = dict(TEST_STRATEGY)
    updated["description"] = "已更新描述"
    resp = client.put(f"/api/strategies/{TEST_STRATEGY['name']}", json=updated)
    data = expect_ok(resp, "PUT 更新策略成功")
    check("更新后 description 生效", data.get("description") == "已更新描述", f"desc={data.get('description')}")

    # 3.3 删除
    resp = client.delete(f"/api/strategies/{TEST_STRATEGY['name']}")
    expect_ok(resp, "DELETE 删除策略成功")
    resp = client.get(f"/api/strategies/{TEST_STRATEGY['name']}")
    check("删除后查询返回 404", resp.json().get("code") == 404, f"body={resp.json()}")

    # 3.4 参数校验（空 name）
    resp = client.post("/api/strategies", json={"name": "", "category": "x"})
    check("空 name 参数校验失败", resp.json().get("code") == 1, f"body={resp.json()}")


def test_price_refresh(client: httpx.Client) -> None:
    print("\n== 4. 价格 refresh（mock/在线抓取 + 汇率换算入库）==")
    resp = client.post("/api/prices/refresh", json={"server": "en"})
    data = expect_ok(resp, "价格刷新接口成功")
    check("汇率 > 0", data.get("chaos_per_divine", 0) > 0, f"rate={data.get('chaos_per_divine')}")
    check("成功数 > 0", data.get("succeeded", 0) > 0, f"succeeded={data.get('succeeded')}")


def test_price_query(client: httpx.Client) -> None:
    print("\n== 5. 价格查询（当前价/历史 + 汇率换算正确性）==")
    item = "Reality Fragment"
    resp = client.get(f"/api/prices/{item}?server=en")
    data = expect_ok(resp, "当前价查询成功")
    check("返回物品名正确", data.get("item_name_en") == item, f"item={data.get('item_name_en')}")
    # 双字段始终有值
    check("price_chaos 有值", data.get("price_chaos", 0) > 0, f"chaos={data.get('price_chaos')}")
    check("price_divine 有值", data.get("price_divine", 0) > 0, f"divine={data.get('price_divine')}")
    # 换算校验：chaos = divine × 汇率（优先 divine 口径）
    if data.get("price_divine") and data.get("chaos_per_divine"):
        expect_chaos = round(data["price_divine"] * data["chaos_per_divine"], 4)
        check("chaos = divine × 汇率", abs(data["price_chaos"] - expect_chaos) < 0.01,
              f"chaos={data['price_chaos']} expect={expect_chaos}")

    # 历史
    resp = client.get(f"/api/prices/{item}/history?server=en&days=7")
    hist = expect_ok(resp, "价格历史查询成功")
    check("历史至少 1 个点", len(hist.get("points", [])) >= 1, f"points={len(hist.get('points', []))}")

    # cn 服务器预留校验
    resp = client.get(f"/api/prices/{item}?server=cn")
    check("cn 服务器返回预留提示", resp.json().get("code") == 1, f"body={resp.json()}")

    # 不存在物品
    resp = client.get("/api/prices/Nonexistent%20Item?server=en")
    check("不存在物品返回 404", resp.json().get("code") == 404, f"body={resp.json()}")


def main() -> None:
    global PASS, FAIL
    print(f"连接后端: {BASE_URL}")
    with httpx.Client(base_url=BASE_URL, timeout=30) as client:
        test_health(client)
        test_strategy_sync(client)
        test_strategy_crud(client)
        test_price_refresh(client)
        test_price_query(client)

    print("\n" + "=" * 50)
    print(f"测试结果: PASS={PASS} FAIL={FAIL}")
    if FAIL > 0:
        print("存在失败的测试项！")
        sys.exit(1)
    print("全部测试通过 ✔")


if __name__ == "__main__":
    main()
