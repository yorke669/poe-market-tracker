"""临时录入脚本：贤主84/85 boss + 13 个物品 + 物品→boss 关联。"""
from app.core.database import SessionLocal
from app.modules.boss.dto import BossCreateReq
from app.modules.boss.service import BossService
from app.modules.item.dto import ItemCreateReq
from app.modules.item.service import ItemService
from app.modules.itemdrop.dto import ItemDropCreateReq
from app.modules.itemdrop.service import ItemDropService

boss_svc = BossService()
item_svc = ItemService()
drop_svc = ItemDropService()

# (中文名, 英文名, item_type)
ITEMS = [
    ("现实碎片", "Reality Fragment", "Fragment"),
    ("无所遁形 (iLvl 87)", "Unidentified Impossible Escape (iLvl 87)", "UniqueJewel"),
    ("维里迪的面纱", "Viridi's Veil", "UniqueAccessory"),
    ("女神的恩典", "Grace of the Goddess", "UniqueWeapon"),
    ("茁育助长", "Progenesis", "UniqueFlask"),
    ("觉醒赋予辅助 (Lvl 1)", "Awakened Empower Support (Lvl 1)", "SkillGem"),
    ("觉醒增强辅助 (Lvl 1)", "Awakened Enhance Support (Lvl 1)", "SkillGem"),
    ("觉醒启迪辅助 (Lvl 1)", "Awakened Enlighten Support (Lvl 1)", "SkillGem"),
    ("日蚀辅助 (Lvl 1)", "Eclipse Support (Lvl 1)", "SkillGem"),
    ("闪亮遗物钥匙", "Shiny Reliquary Key", "Fragment"),
    ("潜能奇珍", "Curio of Potential", "Fragment"),
    ("逆转规则辅助 (Lvl 1)", "Invert the Rules Support (Lvl 1)", "SkillGem"),
    ("冲突石", "Orb of Conflict", "Currency"),
]

# 物品归属 boss：84 或 85
# 贤主84: 常规贤主专属掉落；贤主85: 高级/觉醒/85特有掉落
BOSS_OF_ITEM = {
    "Reality Fragment": "85",
    "Unidentified Impossible Escape (iLvl 87)": "85",
    "Viridi's Veil": "84",
    "Grace of the Goddess": "84",
    "Progenesis": "84",
    "Awakened Empower Support (Lvl 1)": "85",
    "Awakened Enhance Support (Lvl 1)": "85",
    "Awakened Enlighten Support (Lvl 1)": "85",
    "Eclipse Support (Lvl 1)": "85",
    "Shiny Reliquary Key": "85",
    "Curio of Potential": "84",
    "Invert the Rules Support (Lvl 1)": "85",
    "Orb of Conflict": "84",
}

with SessionLocal() as db:
    # 1. 创建 boss
    boss_84 = boss_svc.create_boss(db, BossCreateReq(name="贤主 84", name_en="The Maven 84", zone="贤者的试炼场"))
    boss_85 = boss_svc.create_boss(db, BossCreateReq(name="贤主 85", name_en="The Maven 85", zone="贤者的试炼场"))
    db.commit()
    boss_map = {"84": boss_84.boss_uuid, "85": boss_85.boss_uuid}
    print(f"Boss 创建完成: 贤主84={boss_84.boss_uuid[:8]} 贤主85={boss_85.boss_uuid[:8]}")

    # 2. 创建物品
    item_uuids = {}
    for cn, en, itype in ITEMS:
        r = item_svc.create_item(db, ItemCreateReq(name_en=en, name_cn=cn, item_type=itype))
        item_uuids[en] = r.item_uuid
    db.commit()
    print(f"物品创建完成: {len(item_uuids)} 个")

    # 3. 建立物品→boss 关联
    count = 0
    for en, boss_key in BOSS_OF_ITEM.items():
        drop_svc.create_drop(
            db,
            ItemDropCreateReq(
                item_uuid=item_uuids[en],
                drop_source="boss",
                boss_uuid=boss_map[boss_key],
                note=f"贤主 {boss_key} 掉落",
            ),
        )
        count += 1
    db.commit()
    print(f"掉落关联创建完成: {count} 条")
