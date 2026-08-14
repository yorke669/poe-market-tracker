#!/usr/bin/env python3
"""从国服 API 获取翻译数据"""

import json
import httpx
from pathlib import Path
from datetime import datetime


def main():
    """主函数"""

    # API 地址
    cn_api_url = "https://poe.game.qq.com/api/trade/data/"
    backup_url = "https://gitee.com/a643226422/poe1/raw/master/"

    # 输出目录
    output_dir = Path("/Users/xingyuke/Windows/code/ai/POE/backend/config/poe_cn_api")
    output_dir.mkdir(parents=True, exist_ok=True)

    # 请求头
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "application/json",
    }

    # 要获取的数据类型
    data_types = ["stats", "static", "items", "filters"]

    print(f"开始获取国服 API 数据...")
    print(f"API 地址: {cn_api_url}")
    print(f"输出目录: {output_dir}")
    print()

    for data_type in data_types:
        print(f"获取 {data_type} 数据...")

        # 尝试主地址
        url = f"{cn_api_url}{data_type}"

        try:
            with httpx.Client(timeout=30) as client:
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
            print(f"✗ 主地址获取失败: {e}")

            # 尝试备用地址
            print(f"  尝试备用地址...")
            backup_api_url = f"{backup_url}{data_type}"

            try:
                with httpx.Client(timeout=30) as client:
                    response = client.get(backup_api_url, headers=headers)
                    response.raise_for_status()

                    data = response.json()

                output_file = output_dir / f"{data_type}.json"
                with open(output_file, "w", encoding="utf-8") as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)

                print(f"✓ 成功保存 {data_type}.json (备用地址)")

            except Exception as e2:
                print(f"✗ 备用地址也失败: {e2}")

        print()

    # 提取 "内有房间" 类型的翻译
    print("提取 '内有房间' 类型的翻译...")
    stats_file = output_dir / "stats.json"

    if stats_file.exists():
        with open(stats_file, "r", encoding="utf-8") as f:
            stats_data = json.load(f)

        # 提取 pseudo_temple 类型的词缀
        room_translations = {}

        for category in stats_data.get("result", []):
            for entry in category.get("entries", []):
                entry_id = entry.get("id", "")
                entry_text = entry.get("text", "")

                # 检查是否是 "内有房间" 类型
                if "pseudo_temple" in entry_id:
                    # 提取英文名称（去掉 "Has Room: "）
                    if entry_text.startswith("Has Room: "):
                        en_name = entry_text.replace("Has Room: ", "")
                        # 中文翻译需要从另一个地方获取
                        # 这里先记录 ID 和英文名称
                        room_translations[en_name] = {
                            "id": entry_id,
                            "en": en_name,
                            "cn": ""  # 需要从其他地方获取中文
                        }

        # 保存房间翻译
        room_file = output_dir / "room_translations.json"
        with open(room_file, "w", encoding="utf-8") as f:
            json.dump(room_translations, f, ensure_ascii=False, indent=2)

        print(f"✓ 提取了 {len(room_translations)} 个 '内有房间' 类型的词缀")

    print("\n完成！")


if __name__ == "__main__":
    main()