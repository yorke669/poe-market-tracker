#!/usr/bin/env python3
"""从国际服 API 获取数据"""

import json
import httpx
from pathlib import Path
from datetime import datetime


def main():
    """主函数"""

    # API 地址
    en_api_url = "https://www.pathofexile.com/api/trade/data/"

    # 输出目录
    output_dir = Path("/Users/xingyuke/Windows/code/ai/POE/backend/config/poe_en_api")
    output_dir.mkdir(parents=True, exist_ok=True)

    # 请求头
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "application/json",
    }

    # 要获取的数据类型
    data_types = ["stats", "static", "items", "filters"]

    print(f"开始获取国际服 API 数据...")
    print(f"API 地址: {en_api_url}")
    print(f"输出目录: {output_dir}")
    print()

    with httpx.Client(timeout=60) as client:
        for data_type in data_types:
            print(f"获取 {data_type} 数据...")

            url = f"{en_api_url}{data_type}"

            try:
                response = client.get(url, headers=headers)
                response.raise_for_status()

                # 解析 JSON
                data = response.json()

                # 保存到文件
                output_file = output_dir / f"{data_type}.json"
                with open(output_file, "w", encoding="utf-8") as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)

                print(f"✓ 成功保存 {data_type}.json ({len(json.dumps(data))} 字节)")

            except Exception as e:
                print(f"✗ 获取失败: {e}")

            print()

    print("完成！")


if __name__ == "__main__":
    main()