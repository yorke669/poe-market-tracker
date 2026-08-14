# POE API 数据获取与翻译映射

## API 接口信息

### 国际服 API（英文）

- **基础地址**: `https://www.pathofexile.com/api/trade/data/`
- **端点**:
  - `stats` - 词缀数据
  - `static` - 静态数据
  - `items` - 物品数据
  - `filters` - 过滤器数据

### 国服 API（中文）

- **基础地址**: `https://poe.game.qq.com/api/trade/data/`
- **备用地址**: `https://gitee.com/a643226422/poe1/raw/master/`
- **端点**:
  - `stats` - 词缀数据
  - `static` - 静态数据
  - `items` - 物品数据
  - `filters` - 过滤器数据

## 数据存储位置

```
backend/config/
├── poe_en_api/          # 国际服数据（英文）
│   ├── stats.json       # 词缀数据 (2208170 字节)
│   ├── static.json      # 静态数据 (202672 字节)
│   ├── items.json       # 物品数据 (370691 字节)
│   └── filters.json     # 过滤器数据 (19012 字节)
│
└── poe_cn_api/          # 国服数据（中文）
    ├── stats.json       # 词缀数据 (2831709 字节)
    ├── static.json      # 静态数据 (222518 字节)
    ├── items.json       # 物品数据 (520988 字节)
    ├── filters.json     # 过滤器数据 (22658 字节)
    └── temple_room_translations.json  # 瓦尔寺庙房间翻译 (86 个)
```

## 数据获取脚本

### 1. 获取国际服数据

**脚本**: `backend/scripts/fetch_poe_en_api.py`

**运行**:
```bash
cd backend
uv run python scripts/fetch_poe_en_api.py
```

**功能**:
- 从国际服 API 获取 `stats`、`static`、`items`、`filters` 数据
- 保存到 `backend/config/poe_en_api/` 目录

### 2. 获取国服数据

**脚本**: `backend/scripts/fetch_poe_cn_api.py`

**运行**:
```bash
cd backend
uv run python scripts/fetch_poe_cn_api.py
```

**功能**:
- 从国服 API 获取 `stats`、`static`、`items`、`filters` 数据
- 如果主地址失败，自动尝试备用地址
- 保存到 `backend/config/poe_cn_api/` 目录

### 3. 提取瓦尔寺庙房间翻译

**脚本**: `backend/scripts/extract_temple_translations.py`

**运行**:
```bash
cd backend
uv run python scripts/extract_temple_translations.py
```

**功能**:
- 从 `poe_cn_api/stats.json` 提取 `pseudo_temple` 类型的词缀
- 提取 86 个瓦尔寺庙房间翻译
- 保存到 `backend/config/poe_cn_api/temple_room_translations.json`

## 数据结构

### stats.json 结构

```json
{
  "result": [
    {
      "label": "综合",
      "entries": [
        {
          "id": "pseudo.pseudo_temple_corruption_room_3",
          "text": "Has Room: Locus of Corruption (Tier 3)",  // 国际服
          "text": "内有房间：腐化蝗群（3 阶）",              // 国服
          "type": "pseudo",
          "option": {
            "options": [
              {"id": 1, "text": "开启房间"},
              {"id": 2, "text": "关闭的房间"}
            ]
          }
        }
      ]
    }
  ]
}
```

### temple_room_translations.json 结构

```json
{
  "Apex of Ascension": {
    "id": "pseudo.pseudo_temple_apex",
    "en": "Apex of Ascension",
    "cn": "阿佐亚特之巅",
    "tier": null
  },
  "Poison Room (Tier 1)": {
    "id": "pseudo.pseudo_temple_poison_room_1",
    "en": "Poison Room (Tier 1)",
    "cn": "烈毒花园（1 阶）",
    "tier": 1
  }
}
```

## POE Trade zh 插件映射逻辑

### 核心逻辑

1. **同时获取国际服和国服数据**
   ```javascript
   // 国际服 API（英文）
   let { stats } = await fetch('https://www.pathofexile.com/api/trade/data/stats')
   
   // 国服 API（中文）
   let { stats: zh_stats } = await fetch('https://poe.game.qq.com/api/trade/data/stats')
   ```

2. **通过 ID 建立映射**
   ```javascript
   // 构建国服映射表
   let translate_stat = {}
   zh_stats.result.forEach((category) => {
       category.entries.forEach((item) => {
           translate_stat[item.id] = item.text
       })
   })
   
   // 处理国际服数据
   stats.result.forEach((category) => {
       category.entries.forEach((item) => {
           // item.id: "pseudo.pseudo_temple_corruption_room_3"
           // item.text: "Has Room: Locus of Corruption (Tier 3)"
           
           // 保存英文
           affix[item.id] = {u: item.text}
           
           // 通过 ID 查找中文翻译
           let haveTranslate = translate_stat[item.id]
           // haveTranslate: "内有房间：腐化蝗群（3 阶）"
           
           // 保存中文
           affix[item.id].z = haveTranslate
       })
   })
   ```

3. **处理瓦尔寺庙房间**
   ```javascript
   if (!!~item.id.search('pseudo_temple')) {
       // 提取英文名称（去掉 "Has Room: "）
       let usname = item.text.replace("Has Room: ", "")
       // usname: "Locus of Corruption (Tier 3)"
       
       // 提取中文名称（去掉 "内有房间："）
       let zhname = translate_stat[item.id].replace(/内?有房间：/, '')
       // zhname: "腐化蝗群（3 阶）"
       
       // 建立映射
       affix.roomxz[usname] = zhname
   }
   ```

### 映射关系

- `affix[id].u` = 英文原文
- `affix[id].z` = 中文翻译
- `affix.roomxz[英文名称]` = 中文名称

## 使用示例

### 查询词缀翻译

```python
import json
from pathlib import Path

# 读取国际服和国服数据
en_stats = json.load(open('config/poe_en_api/stats.json'))
cn_stats = json.load(open('config/poe_cn_api/stats.json'))

# 构建映射
en_map = {}
for category in en_stats['result']:
    for entry in category['entries']:
        en_map[entry['id']] = entry['text']

cn_map = {}
for category in cn_stats['result']:
    for entry in category['entries']:
        cn_map[entry['id']] = entry['text']

# 查询翻译
entry_id = "pseudo.pseudo_temple_corruption_room_3"
print(f"英文: {en_map[entry_id]}")  # Has Room: Locus of Corruption (Tier 3)
print(f"中文: {cn_map[entry_id]}")  # 内有房间：腐化蝗群（3 阶）
```

### 查询瓦尔寺庙房间翻译

```python
import json
from pathlib import Path

# 读取翻译文件
temple_translations = json.load(open('config/poe_cn_api/temple_room_translations.json'))

# 查询翻译
en_name = "Poison Room (Tier 1)"
print(f"{en_name} -> {temple_translations[en_name]['cn']}")
# Poison Room (Tier 1) -> 烈毒花园（1 阶）
```

## 注意事项

1. **API 访问限制**: 国际服 API 可能需要登录或使用代理
2. **数据更新**: 建议定期更新数据（每周或每次游戏更新后）
3. **数据一致性**: 国际服和国服的 ID 必须一致才能建立映射
4. **备用地址**: 国服 API 提供了 Gitee 备用地址，主地址失败时自动切换

## 相关脚本

- `backend/scripts/fetch_poe_en_api.py` - 获取国际服数据
- `backend/scripts/fetch_poe_cn_api.py` - 获取国服数据
- `backend/scripts/extract_temple_translations.py` - 提取瓦尔寺庙房间翻译