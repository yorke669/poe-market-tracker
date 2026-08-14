"""修正物品名称：去掉等级后缀 (Lvl N) / (iLvl N)。

poe.ninja 返回的物品 name 不带等级后缀（技能宝石等级在 gemLevel 字段，
iLvl 变体不区分）。为兼容纯精确匹配，items 表的 name_en 使用不带后缀的基础名。
"""
from app.core.database import SessionLocal
from app.modules.item.dao import ItemDao

# name_en: (新英文名, 新中文名)
RENAME = {
    "Awakened Empower Support (Lvl 1)": ("Awakened Empower Support", "觉醒赋予辅助"),
    "Awakened Enhance Support (Lvl 1)": ("Awakened Enhance Support", "觉醒增强辅助"),
    "Awakened Enlighten Support (Lvl 1)": ("Awakened Enlighten Support", "觉醒启迪辅助"),
    "Eclipse Support (Lvl 1)": ("Eclipse Support", "日蚀辅助"),
    "Invert the Rules Support (Lvl 1)": ("Invert the Rules Support", "逆转规则辅助"),
    "Impossible Escape (iLvl 87)": ("Impossible Escape", "无所遁形"),
}

with SessionLocal() as db:
    for i in ItemDao.list_all(db):
        if i.name_en in RENAME:
            new_en, new_cn = RENAME[i.name_en]
            print(f"{i.name_en:<40} -> {new_en}  (cn: {i.name_cn} -> {new_cn})")
            i.name_en = new_en
            i.name_cn = new_cn
    db.commit()
    print("改名完成")
