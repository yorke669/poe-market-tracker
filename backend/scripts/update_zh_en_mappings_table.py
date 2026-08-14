"""更新 zh_en_mappings 表结构。

将 key_en 和 value_cn 字段从 String(500) 改为 Text，以支持更长的文本。
"""
import sys
from pathlib import Path

# 添加 backend 目录到 Python 路径
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from sqlalchemy import create_engine, text

from app.core.config import settings


def update_table():
    """更新表结构。"""
    engine = create_engine(settings.database.url, echo=True)
    
    with engine.connect() as conn:
        # 修改字段类型
        conn.execute(text("""
            ALTER TABLE zh_en_mappings 
            ALTER COLUMN key_en TYPE TEXT,
            ALTER COLUMN value_cn TYPE TEXT
        """))
        conn.commit()
    
    print("表结构更新完成")


if __name__ == "__main__":
    update_table()