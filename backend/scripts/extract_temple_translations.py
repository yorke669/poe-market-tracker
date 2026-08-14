#!/usr/bin/env python3
"""从国服 API stats.json 提取瓦尔寺庙房间翻译"""

import json
import re
from pathlib import Path


def main():
    """主函数"""

    # 文件路径
    stats_file = Path("/Users/xingyuke/Windows/code/ai/POE/backend/config/poe_cn_api/stats.json")
    output_file = Path("/Users/xingyuke/Windows/code/ai/POE/backend/config/poe_cn_api/temple_room_translations.json")

    # 读取 stats.json
    print("读取 stats.json...")
    with open(stats_file, "r", encoding="utf-8") as f:
        stats_data = json.load(f)

    # 提取 pseudo_temple 类型的词缀
    temple_translations = {}

    for category in stats_data.get("result", []):
        for entry in category.get("entries", []):
            entry_id = entry.get("id", "")
            entry_text = entry.get("text", "")

            # 检查是否是 pseudo_temple 类型
            if "pseudo_temple" in entry_id:
                # 提取中文名称（去掉 "内有房间：" 或 "有房间："）
                cn_name = entry_text.replace("内有房间：", "").replace("有房间：", "")

                # 从 ID 中提取英文名称
                # 例如：pseudo.pseudo_temple_apex -> Apex
                # 例如：pseudo.pseudo_temple_poison_room_1 -> Poison Room (Tier 1)
                id_parts = entry_id.replace("pseudo.pseudo_temple_", "").split("_")

                # 构建英文名称
                if id_parts[-1].isdigit():
                    # 有阶数
                    tier = id_parts[-1]
                    name_parts = id_parts[:-1]
                    en_name = " ".join(word.capitalize() for word in name_parts) + f" (Tier {tier})"
                else:
                    # 无阶数
                    en_name = " ".join(word.capitalize() for word in id_parts)

                # 特殊处理
                if en_name == "Apex":
                    en_name = "Apex of Ascension"

                temple_translations[en_name] = {
                    "id": entry_id,
                    "en": en_name,
                    "cn": cn_name,
                    "tier": int(id_parts[-1]) if id_parts[-1].isdigit() else None
                }

    print(f"提取了 {len(temple_translations)} 个瓦尔寺庙房间翻译")

    # 保存到文件
    print(f"\n保存到 {output_file}...")
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(temple_translations, f, ensure_ascii=False, indent=2)

    print(f"✓ 已保存")

    # 显示示例
    print(f"\n示例:")
    for i, (en, data) in enumerate(list(temple_translations.items())[:10]):
        print(f"  {i+1}. {en} -> {data['cn']}")


if __name__ == "__main__":
    main()