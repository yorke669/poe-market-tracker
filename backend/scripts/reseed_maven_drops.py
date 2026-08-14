"""按 poe 怪物掉落页面截图数据，调整贤主物品→boss 关联。

按图分组：
- 'Uber'（贤主终极形态） → 贤主 85
- 'Both'（84/85 共有）  → 贤主 84 + 贤主 85 两条
- 'Items found'（普通）  → 贤主 84
"""
from app.core.database import SessionLocal
from app.modules.item.dao import ItemDao
from app.modules.boss.dao import BossDao
from app.modules.itemdrop.dao import ItemDropDao
from app.core.models import ItemDrop

# (英文名, drop_rate, boss): boss ∈ {"84", "85", "both"}
# drop_rate 来自截图百分比；"both" = 84/85 两条
ITEMS_DROP = [
    # Uber（贤主 85 终极）
    ("Viridi's Veil", 0.52, "85"),
    ("Impossible Escape (iLvl 87)", 0.33, "85"),
    ("Grace of the Goddess", 0.13, "85"),
    ("Progenesis", 0.02, "85"),
    ("Awakened Empower Support (Lvl 1)", 0.000833, "85"),  # ~0.25%/3
    ("Awakened Enhance Support (Lvl 1)", 0.000833, "85"),
    ("Awakened Enlighten Support (Lvl 1)", 0.000833, "85"),
    ("Shiny Reliquary Key", 0.015, "85"),
    ("Curio of Potential", 0.05, "85"),
    # Both（84·85 共有）
    ("Eclipse Support (Lvl 1)", 0.05, "both"),
    ("Invert the Rules Support (Lvl 1)", 0.05, "both"),
    ("Orb of Conflict", 0.35, "both"),
    ("Reality Fragment", 0.0, "both"),  # 现实碎片图中未列出，按共有处理
]

with SessionLocal() as db:
    # 1. 清掉旧关联
    for d in list(ItemDropDao.list_all(db)):
        db.delete(d)
    db.commit()
    print("清掉旧关联")

    # 2. 建立新关联
    items = {i.name_en: i.item_uuid for i in ItemDao.list_all(db)}
    bosses = {b.name: b.boss_uuid for b in BossDao.list_all(db)}
    uuid84 = bosses["贤主 84"]
    uuid85 = bosses["贤主 85"]

    created = 0
    for en, rate, boss_key in ITEMS_DROP:
        iu = items.get(en)
        if not iu:
            print(f"  跳过（无物品）: {en}")
            continue
        targets = [("84", uuid84), ("85", uuid85)] if boss_key == "both" else [(boss_key, bosses[f"贤主 {boss_key}"])]
        for bkey, buuid in targets:
            db.add(ItemDrop(
                item_uuid=iu,
                drop_source="boss",
                boss_uuid=buuid,
                drop_rate=rate if rate > 0 else None,
                drop_rate_confidence="estimate" if rate > 0 else "unknown",
                note=f"贤主 {bkey}（截图数据）",
            ))
            created += 1
    db.commit()
    print(f"建立新关联: {created} 条")

    # 验证展示
    print("\n=== 物品→Boss 最终归属 ===")
    items_by_uuid = {v: k for k, v in items.items()}
    bosses_by_uuid = {v: k for k, v in bosses.items()}
    for d in ItemDropDao.list_all(db):
        iname = items_by_uuid.get(d.item_uuid, "?")
        bname = bosses_by_uuid.get(d.boss_uuid, "?")
        rate = f"{d.drop_rate*100:.1f}%" if d.drop_rate else "未知"
        print(f"  {iname:<40} -> {bname}  ({rate})")