#!/usr/bin/env python3
"""从国服 API 获取词缀翻译数据"""

import json
import urllib.request
import urllib.error
from pathlib import Path
from typing import Dict


def fetch_cn_stats() -> Dict:
    """从国服 API 获取词缀数据"""
    url = "https://poe.game.qq.com/api/trade/data/stats"
    
    print(f"正在从国服 API 获取词缀数据...")
    print(f"URL: {url}")
    
    try:
        with urllib.request.urlopen(url, timeout=30) as response:
            data = json.loads(response.read().decode('utf-8'))
            print(f"✓ 成功获取词缀数据")
            return data
    except Exception as e:
        print(f"✗ 获取失败: {e}")
        return None


def extract_affix_translations(stats_data: Dict) -> Dict[str, str]:
    """提取词缀翻译映射"""
    translations = {}
    
    if not stats_data or 'result' not in stats_data:
        return translations
    
    for category in stats_data['result']:
        if 'entries' not in category:
            continue
        
        for entry in category['entries']:
            if 'text' not in entry:
                continue
            
            # 提取英文和中文文本
            text = entry['text']
            
            # 如果文本包含中文，说明是翻译后的
            if any('\u4e00' <= char <= '\u9fff' for char in text):
                # 尝试从原始数据中提取英文
                if 'option' in entry:
                    # 选项型词缀
                    for option_key, option_data in entry.get('option', {}).items():
                        if isinstance(option_data, dict) and 'text' in option_data:
                            option_text = option_data['text']
                            # 这里需要根据实际情况处理
                else:
                    # 普通词缀，直接使用
                    translations[entry.get('id', '')] = text
    
    return translations


def save_affix_translations(translations: Dict[str, str]):
    """保存词缀翻译到文件"""
    output_file = Path(__file__).parent.parent / "config" / "item_data_cn" / "affix_cn.json"
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(translations, f, ensure_ascii=False, indent=2)
    
    print(f"✓ 保存词缀翻译到: {output_file}")
    print(f"  共 {len(translations)} 条")


def main():
    print("=" * 80)
    print("从国服 API 获取词缀翻译")
    print("=" * 80)
    
    # 获取数据
    stats_data = fetch_cn_stats()
    
    if not stats_data:
        print("\n获取数据失败，请检查网络连接或 API 地址")
        return
    
    # 提取翻译
    print(f"\n提取词缀翻译...")
    translations = extract_affix_translations(stats_data)
    
    # 保存
    save_affix_translations(translations)
    
    print("\n" + "=" * 80)
    print("完成！")
    print("=" * 80)


if __name__ == "__main__":
    main()